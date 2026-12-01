"""Task 2: clean, tokenize, remove stopwords, lemmatize."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config import read_csv, run_step, write_csv
from src.text import lemmas, light_clean, normalize, tokenize


def step(paths, args):
    print("Task 2: preprocessing")
    df = read_csv(paths.raw, "Run scripts/01_merge_raw.py first.")
    df["text_light"] = df.comment_text.map(light_clean)
    df["tokens"] = df.comment_text.map(lambda t: " ".join(tokenize(normalize(t))))
    df["text_clean"] = df.comment_text.map(lambda t: " ".join(lemmas(t)))
    df["is_empty_clean"] = df.text_clean == ""
    write_csv(df[["comment_id", "comment_text", "text_light", "tokens", "text_clean", "is_empty_clean"]],
              paths.cleaned)
    print(f"  {df.is_empty_clean.sum()} comments have no words left after cleaning (kept and flagged)")


if __name__ == "__main__":
    run_step(step, __doc__)
