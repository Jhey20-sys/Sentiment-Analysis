"""Settings, folder paths and small helpers shared by every step."""
import argparse
import sys
from pathlib import Path

import pandas as pd

SEED = 42
N_MEMBERS = 5
TARGET_COMMENTS = 1000      # Task 1 of the brief
OVERLAP = 100               # comments labeled by all members, to measure agreement
TEST_SIZE = 0.20
MIN_PER_CLASS = 10          # fewer labels than this cannot be split and cross-validated

LABELS = ["negative", "neutral", "positive"]
RAW_COLUMNS = ["comment_text", "timestamp", "reaction", "source_id"]
LEXICONS = ["vader", "textblob", "afinn"]

# score >= upper -> positive, score <= lower -> negative, otherwise neutral.
# AFINN scores are whole numbers, so +/-1 means "any non-zero score".
THRESHOLDS = {"vader": (-0.05, 0.05), "textblob": (-0.05, 0.05), "afinn": (-1, 1)}

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class NotReady(Exception):
    """A step needs something from the group first (comments, labels, fixes)."""


class Paths:
    def __init__(self, root=PROJECT_ROOT):
        root = Path(root)
        self.members = root / "data/raw/members"
        self.raw = root / "data/raw/raw_comments.csv"
        self.sources = root / "data/raw/sources.csv"
        self.name_review = root / "data/raw/review/possible_names.csv"
        self.cleaned = root / "data/processed/cleaned_comments.csv"
        self.label_dir = root / "data/labels"
        self.adjudication = self.label_dir / "adjudication.csv"
        self.labels = self.label_dir / "labels.csv"
        self.results = root / "outputs/results"
        self.figures = root / "outputs/figures"
        self.lexicon = self.results / "lexicon_results.csv"
        self.agreement = self.results / "label_agreement.txt"
        self.ml = self.results / "ml_results.txt"
        self.predictions = self.results / "test_predictions.csv"
        self.comparison = self.results / "method_comparison.csv"
        self.errors = self.results / "misclassified_examples.csv"
        self.confusion = self.figures / "confusion_matrix.png"

    def sheet(self, member):
        return self.label_dir / f"label_sheet_member_{member}.csv"


def read_csv(path, hint="", encoding="utf-8-sig"):
    """Read as text. 'NA' or 'null' typed by a commenter stays text."""
    if not Path(path).exists():
        raise NotReady(f"Missing {path}. {hint}")
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding=encoding)


def write_csv(df, path):
    """utf-8-sig so Excel shows emoji and accents correctly."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"  wrote {path.name} ({len(df)} rows)")


def run_step(step, description, extra_args=None):
    """Command-line wrapper. Exit code 2 means 'waiting on the group'."""
    # Windows consoles may not be UTF-8; never crash on an emoji.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--root", default=PROJECT_ROOT, help="project folder (used by tests)")
    if extra_args:
        extra_args(parser)
    args = parser.parse_args()
    try:
        step(Paths(args.root), args)
    except NotReady as reason:
        print(f"\nSTOPPED: {reason}")
        sys.exit(2)
