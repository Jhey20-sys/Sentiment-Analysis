"""Task 4: TF-IDF with Logistic Regression and Naive Bayes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from src import plots
from src.config import LABELS, MIN_PER_CLASS, SEED, TEST_SIZE, NotReady, read_csv, run_step, write_csv

MODELS = {
    "Logistic Regression": (LogisticRegression(max_iter=2000, class_weight="balanced"),
                            {"clf__C": [0.3, 1, 3, 10]}),
    "Naive Bayes": (MultinomialNB(), {"clf__alpha": [0.1, 0.5, 1.0]}),
}


def search(classifier, grid):
    # The text is already tokenized by step 2, so TF-IDF only splits on spaces.
    # Inside the Pipeline, TF-IDF is fitted on training folds only (no leakage).
    tfidf = TfidfVectorizer(tokenizer=str.split, token_pattern=None, lowercase=False)
    return GridSearchCV(Pipeline([("tfidf", tfidf), ("clf", classifier)]),
                        {"tfidf__ngram_range": [(1, 1), (1, 2)], "tfidf__min_df": [1, 2], **grid},
                        scoring="f1_macro", cv=StratifiedKFold(5, shuffle=True, random_state=SEED))


def step(paths, args):
    print("Task 4: machine learning")
    df = read_csv(paths.cleaned, "Run scripts/02_preprocess.py first.")
    df = df.merge(read_csv(paths.labels, "Run scripts/04_merge_labels.py first."), on="comment_id")
    counts = df.label.value_counts().reindex(LABELS, fill_value=0)
    if counts.min() < MIN_PER_CLASS:
        raise NotReady(f"Each class needs at least {MIN_PER_CLASS} labeled comments. Now: {counts.to_dict()}")

    train, test = train_test_split(df, test_size=TEST_SIZE, stratify=df.label, random_state=SEED)
    leaked = train.text_clean.isin(test.text_clean)  # e.g. "Great!" and "great" clean to the same text
    train = train[~leaked]
    if train.label.value_counts().reindex(LABELS, fill_value=0).min() < 5:
        raise NotReady("Too few distinct comments per class to train. Collect or label more.")

    baseline = DummyClassifier(strategy="most_frequent").fit(train[["text_clean"]], train.label)
    predictions = test[["comment_id", "comment_text", "label"]].copy()
    predictions["Majority baseline"] = baseline.predict(test[["text_clean"]])
    report = ["ML-BASED SENTIMENT ANALYSIS", "",
              f"Labeled comments: {len(df)}  {counts.to_dict()}",
              f"Train: {len(train)}   Test: {len(test)}   Seed: {SEED}",
              f"Removed from training (identical to a test comment after cleaning): {leaked.sum()}",
              "Majority-class baseline: accuracy "
              f"{accuracy_score(test.label, predictions['Majority baseline']):.3f}, macro F1 "
              f"{f1_score(test.label, predictions['Majority baseline'], average='macro'):.3f}"]
    matrices = {}
    for name, (classifier, grid) in MODELS.items():
        model = search(classifier, grid).fit(train.text_clean, train.label)
        predictions[name] = model.predict(test.text_clean)
        matrices[name] = confusion_matrix(test.label, predictions[name], labels=LABELS)
        best = model.best_estimator_
        report += ["", "=" * 60, name.upper(), "=" * 60,
                   f"Best settings (5-fold CV on training data): {model.best_params_}",
                   f"CV macro F1: {model.best_score_:.3f}",
                   f"TF-IDF features: {len(best['tfidf'].vocabulary_)}",
                   f"Test accuracy: {accuracy_score(test.label, predictions[name]):.3f}", "",
                   classification_report(test.label, predictions[name], labels=LABELS, digits=3, zero_division=0),
                   "Confusion matrix (rows = true, columns = predicted)",
                   pd.DataFrame(matrices[name], LABELS, LABELS).to_string()]
        if name == "Logistic Regression":
            terms = best["tfidf"].get_feature_names_out()
            report += ["", "Strongest terms per class"]
            for label, weights in zip(best["clf"].classes_, best["clf"].coef_):
                report.append(f"  {label}: " + ", ".join(terms[i] for i in weights.argsort()[::-1][:10]))
    paths.ml.parent.mkdir(parents=True, exist_ok=True)
    paths.ml.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("  wrote ml_results.txt")
    write_csv(predictions, paths.predictions)
    plots.confusion_matrices(matrices, paths.confusion)


if __name__ == "__main__":
    run_step(step, __doc__)
