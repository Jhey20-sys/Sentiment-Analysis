"""Run once: download NLTK data and create empty member files."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from src.config import N_MEMBERS, RAW_COLUMNS, NotReady, run_step, write_csv


def step(paths, args):
    import nltk
    for package in ["stopwords", "wordnet", "omw-1.4", "averaged_perceptron_tagger_eng"]:
        if not nltk.download(package, quiet=True):
            raise NotReady(f"Could not download NLTK '{package}'. Check your internet connection.")
    print("NLTK data ready.")
    for member in range(1, N_MEMBERS + 1):
        path = paths.members / f"member_{member}.csv"
        if not path.exists():  # never touch a file someone has filled in
            write_csv(pd.DataFrame(columns=RAW_COLUMNS), path)


if __name__ == "__main__":
    run_step(step, __doc__)
