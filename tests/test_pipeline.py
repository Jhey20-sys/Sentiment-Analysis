import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.agreement import fleiss_kappa, majority
from src.anonymize import comment_id, possible_names, scrub
from src.config import N_MEMBERS, RAW_COLUMNS, Paths, read_csv
from src.lexicons import score, to_label
from src.text import lemmas, light_clean
from tests.synthetic import comments


def run(name, root, *extra):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / f"{name}.py"), "--root", str(root), *extra],
                          capture_output=True, text=True, encoding="utf-8")


def write_member(root, n, texts, encoding="utf-8-sig", **extra):
    paths = Paths(root)
    paths.members.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame({"comment_text": texts}).reindex(columns=RAW_COLUMNS, fill_value="").assign(**extra)
    df.to_csv(paths.members / f"member_{n}.csv", index=False, encoding=encoding)


@pytest.mark.parametrize("text,expected", [
    ("@juan.dela_cruz agree", "[USER] agree"),
    ("mail me: a.b@ustp.edu.ph ok", "mail me: [EMAIL] ok"),
    ("call 0917-123-4567 now", "call [PHONE] now"),
    ("call +63 917 123 4567", "call [PHONE]"),
    ("see https://www.facebook.com/some.person here", "see [LINK] here"),
    ("https://youtube.com/@someone", "[LINK]"),
    ("see https://example.com/news here", "see https://example.com/news here"),
    ("rating 100/100 on 2026", "rating 100/100 on 2026"),
])
def test_scrub(text, expected):
    assert scrub(text) == expected


def test_names_flagged_and_ids_stable():
    assert possible_names("thanks Juan Cruz for this") == ["Juan Cruz"]
    assert comment_id("Great  Job") == comment_id("great job") != comment_id("great jobs")


def test_preprocessing():
    assert lemmas("The classes weren't good!!! http://x.co/a") == ["class", "not", "good"]
    assert lemmas("I dont like it \U0001F621") == ["not", "like", "\U0001F621"]
    assert lemmas("soooo slow") == ["soo", "slow"]
    assert lemmas("123 !!!") == []
    assert light_clean("[USER] GREAT!!! \U0001F60D") == "GREAT!!! \U0001F60D"


@pytest.mark.parametrize("lex,value,label", [
    ("vader", 0.05, "positive"), ("vader", 0.049, "neutral"), ("vader", -0.05, "negative"),
    ("textblob", 0.0, "neutral"), ("afinn", 1, "positive"), ("afinn", 0, "neutral"), ("afinn", -1, "negative"),
])
def test_thresholds(lex, value, label):
    assert to_label(value, lex) == label


def test_lexicon_direction():
    for lex in ["vader", "textblob", "afinn"]:
        assert score("This is excellent", lex) > 0 > score("This is terrible", lex)


def test_agreement():
    assert fleiss_kappa([["positive"] * 4, ["negative"] * 4]) == 1
    # p_pos = p_neg = .5, every pair split: observed 1/3, expected 1/2 -> -1/3
    assert fleiss_kappa([["positive", "positive", "negative", "negative"]] * 2) == pytest.approx(-1 / 3)
    assert majority(["positive", "positive", "neutral", "negative"]) == "positive"
    assert majority(["positive", "positive", "negative", "negative"]) is None


def test_merge_rejects_identifiers_and_ansi(tmp_path):
    write_member(tmp_path, 1, ["hi"], username="someone")
    result = run("01_merge_raw", tmp_path)
    assert result.returncode == 2 and "username" in result.stdout
    assert not Paths(tmp_path).raw.exists()
    write_member(tmp_path, 1, ["mañana"], encoding="cp1252")
    assert "CSV UTF-8" in run("01_merge_raw", tmp_path).stdout


def test_merge_dedups_and_keeps_na_text(tmp_path):
    write_member(tmp_path, 1, ["Nice one", "NA", "hey @bob"])
    write_member(tmp_path, 2, ["nice  one ", "", "fine"], encoding="utf-8")
    assert run("01_merge_raw", tmp_path).returncode == 0
    raw = read_csv(Paths(tmp_path).raw)
    assert list(raw.comment_text) == ["Nice one", "NA", "hey [USER]", "fine"]
    assert list(raw.columns) == ["comment_id", "comment_text", "timestamp", "reaction"]


def test_empty_project_stops_clearly(tmp_path):
    result = run("run_all", tmp_path)
    assert result.returncode == 2 and "No comments yet" in result.stdout
    assert not Paths(tmp_path).results.exists()


def test_end_to_end(tmp_path):
    paths, rows = Paths(tmp_path), comments()
    truth = {comment_id(text): label for text, label in rows}
    for n in range(N_MEMBERS):
        write_member(tmp_path, n + 1, [text for text, _ in rows[n::N_MEMBERS]])

    result = run("run_all", tmp_path)  # stops for labeling
    assert result.returncode == 2 and "Labeling is not finished" in result.stdout, result.stdout + result.stderr
    assert paths.lexicon.exists() and not paths.ml.exists()

    sheets = {m: read_csv(paths.sheet(m)) for m in range(1, N_MEMBERS + 1)}
    shared = set.intersection(*(set(s.comment_id) for s in sheets.values()))
    assert len(shared) == 60 and set.union(*(set(s.comment_id) for s in sheets.values())) == set(truth)
    assert list(sheets[1].columns) == ["comment_id", "comment_text", "label"]

    tied = sorted(shared)[0]
    for m, sheet in sheets.items():
        sheet["label"] = sheet.comment_id.map(truth)
        # Split the shared comment evenly (2-2 with four members, 2-2-1 with five) so it ties
        half = N_MEMBERS // 2
        sheet.loc[sheet.comment_id == tied, "label"] = (
            "Positive " if m <= half else "negative" if m <= 2 * half else "neutral")
        # sheet 4 simulates Excel saving as ANSI
        sheet.to_csv(paths.sheet(m), index=False, encoding="cp1252" if m == 4 else "utf-8-sig", errors="replace")

    before = paths.sheet(1).read_bytes()
    result = run("run_all", tmp_path)  # stops for the tie
    assert result.returncode == 2 and "tied" in result.stdout, result.stdout + result.stderr
    assert paths.sheet(1).read_bytes() == before
    ties = read_csv(paths.adjudication)
    assert list(ties.comment_id) == [tied]
    ties.assign(label=truth[tied]).to_csv(paths.adjudication, index=False)

    result = run("run_all", tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert dict(read_csv(paths.labels).to_numpy()) == truth
    for path in [paths.raw, paths.cleaned, paths.lexicon, paths.ml, paths.confusion, paths.comparison, paths.errors]:
        assert path.exists(), path
    comparison = read_csv(paths.comparison)
    assert len(comparison) == 6 and set(comparison.test_comments) == {"48"}
    for word in ["accuracy", "precision", "recall", "f1-score", "Confusion matrix"]:
        assert word in paths.ml.read_text(encoding="utf-8")

    # New comments after labeling: refused without --append, existing labels kept with it
    write_member(tmp_path, 1, [t for t, _ in rows[0::N_MEMBERS]] + ["A brand new comment"])
    result = run("run_all", tmp_path)
    assert result.returncode == 2 and "--append" in result.stdout
    assert paths.sheet(1).read_bytes() == before


def test_append_keeps_labels(tmp_path):
    paths = Paths(tmp_path)
    write_member(tmp_path, 1, [f"comment {i}" for i in range(20)])
    assert run("01_merge_raw", tmp_path).returncode == run("03_make_label_sheets", tmp_path).returncode == 0
    for m in range(1, N_MEMBERS + 1):
        read_csv(paths.sheet(m)).assign(label="neutral").to_csv(paths.sheet(m), index=False, encoding="utf-8-sig")
    write_member(tmp_path, 1, [f"comment {i}" for i in range(20 + N_MEMBERS)])
    run("01_merge_raw", tmp_path)
    assert run("03_make_label_sheets", tmp_path).returncode == 2
    assert run("03_make_label_sheets", tmp_path, "--append").returncode == 0
    for m in range(1, N_MEMBERS + 1):
        sheet = read_csv(paths.sheet(m))
        assert (sheet.label == "").sum() == 1 and (sheet.label == "neutral").sum() == len(sheet) - 1
