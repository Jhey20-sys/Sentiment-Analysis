"""Live demo: type a comment and watch each step of the project work on it.

Reads the project files but never changes them.
"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from src.config import LEXICONS, SEED, TEST_SIZE, THRESHOLDS, read_csv, run_step
from src.lexicons import score, to_label
from src.text import lemmas, light_clean, normalize, tokenize

ml = importlib.import_module("scripts.06_ml")
NAMES = {"vader": "VADER", "textblob": "TextBlob", "afinn": "AFINN"}
EXAMPLES = [
    "This song is beautiful, great job!",
    "AI is scary, many people will lose their jobs",
    "What software did you use to make this video?",
    "The song is not good",
    "you're an expert and you compare photoshop to ai. great",
    "I love this ❤",
]


def train_models(paths):
    """Same data, split and settings search as scripts/06_ml.py."""
    df = read_csv(paths.cleaned).merge(read_csv(paths.labels), on="comment_id")
    train, test = train_test_split(df, test_size=TEST_SIZE, stratify=df.label, random_state=SEED)
    train = train[~train.text_clean.isin(test.text_clean)]
    saved = read_csv(paths.predictions).set_index("comment_id").loc[test.comment_id]
    models = {}
    for name, (classifier, grid) in ml.MODELS.items():
        models[name] = ml.search(classifier, grid).fit(train.text_clean, train.label).best_estimator_
        predicted = models[name].predict(test.text_clean)
        print(f"  {name}: trained on {len(train)} comments, test accuracy "
              f"{accuracy_score(test.label, predicted):.3f}, "
              f"same as saved results: {(predicted == saved[name].to_numpy()).sum()}/{len(test)}")
    return models


def show(text, models):
    clean = " ".join(lemmas(text))
    print("\n" + "=" * 70)
    print(f"COMMENT: {text}")
    print("\n1. PREPROCESSING (src/text.py)")
    print(f"   Lowercase, contractions : {normalize(text)}")
    print(f"   Tokens                  : {tokenize(normalize(text))}")
    print(f"   No stopwords, lemmatized: {clean or '(no words left)'}")

    print("\n2. LEXICONS (src/lexicons.py), using the lightly cleaned text")
    for lexicon in LEXICONS:
        value = score(light_clean(text), lexicon)
        low, high = THRESHOLDS[lexicon]
        print(f"   {NAMES[lexicon]:<9} score {value:>6.3f}  ->  {to_label(value, lexicon):<9}"
              f" (negative <= {low}, positive >= {high})")

    print("\n3. MACHINE LEARNING (scripts/06_ml.py), using the fully cleaned text")
    model = models["Logistic Regression"]
    terms = model["tfidf"].get_feature_names_out()
    row = model["tfidf"].transform([clean])
    weights = sorted(zip(row.data, terms[row.indices]), reverse=True)
    print("   TF-IDF: " + (", ".join(f"{t} {w:.2f}" for w, t in weights) or "(no known words)"))
    unknown = sorted(set(clean.split()) - set(terms))
    if unknown:
        print(f"   Never seen in training, so ignored: {', '.join(unknown)}")
    for name, model in models.items():
        chances = dict(zip(model.classes_, model.predict_proba([clean])[0]))
        print(f"   {name:<19} ->  {model.predict([clean])[0]:<9} ("
              + ", ".join(f"{label} {p:.0%}" for label, p in chances.items()) + ")")


def step(paths, args):
    sys.stdin.reconfigure(encoding="utf-8")
    print("Training the models, please wait...")
    models = train_models(paths)
    print("\nExamples:")
    for number, example in enumerate(EXAMPLES, 1):
        print(f"  {number}. {example}")
    while True:
        try:
            text = input("\nType a comment, an example number, or q to quit: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() == "q":
            break
        if text.isdigit() and 1 <= int(text) <= len(EXAMPLES):
            text = EXAMPLES[int(text) - 1]
        if text:
            show(text, models)


if __name__ == "__main__":
    run_step(step, __doc__)
