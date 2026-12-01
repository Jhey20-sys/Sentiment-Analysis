"""Task 3: lexicon-based sentiment (VADER, TextBlob, AFINN) and summary charts."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from src import plots
from src.config import LABELS, LEXICONS, read_csv, run_step, write_csv
from src.lexicons import score, to_label

NAMES = {"vader": "VADER", "textblob": "TextBlob", "afinn": "AFINN"}


def step(paths, args):
    print("Task 3: lexicon sentiment")
    df = read_csv(paths.cleaned, "Run scripts/02_preprocess.py first.")
    out = df[["comment_id", "comment_text"]].copy()
    for lex in LEXICONS:
        out[f"{lex}_score"] = df.text_light.map(lambda t: score(t, lex))
        out[f"{lex}_label"] = out[f"{lex}_score"].map(lambda v: to_label(v, lex))
    write_csv(out, paths.lexicon)

    counts = pd.DataFrame({NAMES[x]: out[f"{x}_label"].value_counts() for x in LEXICONS})
    counts = counts.reindex(LABELS).fillna(0).astype(int).T
    print(counts.to_string())
    plots.stacked_distribution(counts, "Sentiment by lexicon", paths.figures / "lexicon_distribution.png")
    plots.histograms(out[[f"{x}_score" for x in LEXICONS]].set_axis([NAMES[x] for x in LEXICONS], axis=1),
                     paths.figures / "lexicon_scores.png")
    agree = pd.DataFrame({NAMES[a]: {NAMES[b]: (out[f"{a}_label"] == out[f"{b}_label"]).mean()
                                     for b in LEXICONS} for a in LEXICONS})
    plots.agreement_heatmap(agree, paths.figures / "lexicon_agreement.png")


if __name__ == "__main__":
    run_step(step, __doc__)
