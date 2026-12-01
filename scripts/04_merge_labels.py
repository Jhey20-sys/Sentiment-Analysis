"""Combine the members' labels: agreement (Fleiss' kappa), majority vote, ties."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from src.agreement import fleiss_kappa, majority
from src.config import LABELS, N_MEMBERS, NotReady, read_csv, run_step, write_csv


def load_sheet(path):
    hint = "Run scripts/03_make_label_sheets.py first."
    try:
        df = read_csv(path, hint)
    except UnicodeDecodeError:  # re-saved by Excel as ANSI; ids and labels are still intact
        df = read_csv(path, hint, encoding="latin-1")
    if not {"comment_id", "label"} <= set(df.columns):
        raise NotReady(f"{path.name} must keep its comment_id and label columns.")
    df["label"] = df.label.str.strip().str.lower()
    bad = sorted(set(df.label) - set(LABELS) - {""})
    if bad:
        raise NotReady(f"{path.name} has invalid labels {bad}. Use {LABELS}.")
    if df.comment_id.duplicated().any():
        raise NotReady(f"{path.name} lists some comments twice. Remove the repeated rows.")
    return df


def step(paths, args):
    print("Merging labels")
    raw = read_csv(paths.raw, "Run scripts/01_merge_raw.py first.")
    sheets = {m: load_sheet(paths.sheet(m)) for m in range(1, N_MEMBERS + 1)}
    blank = {m: int((s.label == "").sum()) for m, s in sheets.items()}
    if any(blank.values()):
        raise NotReady("Labeling is not finished. Blank labels: "
                       + ", ".join(f"member {m}: {n}" for m, n in blank.items()))
    everything = pd.concat(sheets.values())
    orphans = ~everything.comment_id.isin(raw.comment_id)
    if orphans.any():
        print(f"  WARNING: {orphans.sum()} labels ignored; their comments were edited or removed")
    votes = everything[~orphans].groupby("comment_id").label.apply(list)
    missing = len(raw) - len(votes)
    if missing:
        raise NotReady(f"{missing} comments are on no sheet. Run scripts/03_make_label_sheets.py --append.")

    shared = [v for v in votes if len(v) == N_MEMBERS]
    kappa = fleiss_kappa(shared)
    final = votes.map(majority)

    decided = {}
    if paths.adjudication.exists():
        previous = load_sheet(paths.adjudication)
        decided = dict(zip(previous.comment_id, previous.label))
    ties = raw[raw.comment_id.isin(final[final.isna()].index)][["comment_id", "comment_text"]]
    ties = ties.assign(votes=ties.comment_id.map(votes).str.join(", "),
                       label=ties.comment_id.map(lambda c: decided.get(c, "")))
    if len(ties):
        write_csv(ties, paths.adjudication)
        unresolved = int((ties.label == "").sum())
        if unresolved:
            raise NotReady(f"{unresolved} comments are tied. Agree on a label together in "
                           "data/labels/adjudication.csv, then run this again.")
    final = final.where(final.notna(), final.index.map(dict(zip(ties.comment_id, ties.label))))

    out = raw[["comment_id"]].assign(label=raw.comment_id.map(final))
    write_csv(out, paths.labels)
    lines = [f"Comments labeled: {len(out)}",
             f"Shared comments (labeled by all {N_MEMBERS}): {len(shared)}",
             f"Ties settled by discussion: {len(ties)}",
             "Fleiss' kappa: " + ("not available" if kappa is None else f"{kappa:.3f}"),
             "", out.label.value_counts().reindex(LABELS, fill_value=0).to_string()]
    paths.agreement.parent.mkdir(parents=True, exist_ok=True)
    paths.agreement.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("  " + "\n  ".join(lines[:4]))


if __name__ == "__main__":
    run_step(step, __doc__)
