"""Task 5: compare lexicons and ML on the same held-out test comments."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support

from src import plots
from src.config import LABELS, SEED, read_csv, run_step, write_csv

LEXICON_COLUMNS = {"vader_label": "VADER", "textblob_label": "TextBlob", "afinn_label": "AFINN"}
METHODS = [*LEXICON_COLUMNS.values(), "Logistic Regression", "Naive Bayes", "Majority baseline"]


def bootstrap_f1(true, predicted, rounds=500):
    """95% interval: how much macro F1 could move with a different test sample."""
    rng = np.random.default_rng(SEED)
    values = []
    for _ in range(rounds):
        i = rng.integers(0, len(true), len(true))
        values.append(f1_score(true[i], predicted[i], labels=LABELS, average="macro", zero_division=0))
    return np.percentile(values, [2.5, 97.5])


def step(paths, args):
    print("Task 5: comparison")
    test = read_csv(paths.predictions, "Run scripts/06_ml.py first.")
    lexicon = read_csv(paths.lexicon, "Run scripts/05_lexicon.py first.").rename(columns=LEXICON_COLUMNS)
    test = test.merge(lexicon[["comment_id", *LEXICON_COLUMNS.values()]], on="comment_id", validate="1:1")
    true = test.label.to_numpy(dtype=object)
    rows = []
    for method in METHODS:
        predicted = test[method].to_numpy(dtype=object)
        p, r, f1, _ = precision_recall_fscore_support(true, predicted, labels=LABELS,
                                                      average="macro", zero_division=0)
        low, high = bootstrap_f1(true, predicted)
        rows.append({"method": method, "accuracy": accuracy_score(true, predicted), "macro_precision": p,
                     "macro_recall": r, "macro_f1": f1, "ci_low": low, "ci_high": high, "test_comments": len(test)})
    table = pd.DataFrame(rows).sort_values("macro_f1", ascending=False).round(3)
    write_csv(table, paths.comparison)
    print(table.to_string(index=False))
    plots.f1_bars(table.set_index("method"), paths.figures / "method_comparison.png")

    labels = read_csv(paths.labels)
    human = labels.label.value_counts().reindex(LABELS, fill_value=0).to_frame("Human labels").T
    plots.stacked_distribution(human, "Emotional distribution of the domain",
                               paths.figures / "emotional_distribution.png")
    wrong = test[[*METHODS[:-1]]].ne(test.label, axis=0)
    errors = test.assign(methods_wrong=wrong.sum(axis=1))
    errors = errors[errors.methods_wrong > 0].sort_values("methods_wrong", ascending=False)
    write_csv(errors[["comment_text", "label", *METHODS[:-1], "methods_wrong"]], paths.errors)


if __name__ == "__main__":
    run_step(step, __doc__)
