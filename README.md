# Sentiment Analysis Final Project

Affective Computing, Week 14. Compares lexicon methods (VADER, TextBlob, AFINN) with
TF-IDF + Logistic Regression / Naive Bayes on 1000+ public comments.

## Setup (once per computer)

Windows PowerShell, Python 3.13:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\00_setup.py
```

## Workflow

Run this after each step below. It does everything it can, then says what it is waiting for:

```powershell
.\.venv\Scripts\python.exe scripts\run_all.py
```

1. **Collect.** Read `docs/ethics_checklist.md`. Each member fills `data/raw/members/member_N.csv`
   with about 270 comments (extra, because duplicates are removed). List post links in `data/raw/sources.csv`.
2. **Gather.** Put all member files in `data/raw/members/` on one computer. They are not uploaded
   to git, so send them privately.
3. **Check names.** Review `data/raw/review/possible_names.csv`, remove private people's names
   from the member files and rerun. Finish this before labeling: editing a comment changes its id.
4. **Label.** Follow `docs/labeling_guide.md` to fill `data/labels/label_sheet_member_N.csv`.
5. **Settle ties** together in `data/labels/adjudication.csv`, if it appears.
6. **Write.** Answer `docs/comparative_analysis.md` and follow `docs/presentation_outline.md`.

In Excel, always save as **CSV UTF-8**, or emoji are lost.

If comments are added after labeling starts: `scripts\03_make_label_sheets.py --append`.

## Deliverables

| Task | File | Script |
|---|---|---|
| 1 | `data/raw/raw_comments.csv` | `01_merge_raw.py` |
| 2 | `data/processed/cleaned_comments.csv` | `02_preprocess.py` |
| 3 | `outputs/results/lexicon_results.csv`, `outputs/figures/lexicon_*.png` | `05_lexicon.py` |
| 4 | `outputs/results/ml_results.txt`, `outputs/figures/confusion_matrix.png` | `06_ml.py` |
| 5 | `outputs/results/method_comparison.csv`, `docs/comparative_analysis.md` | `07_compare.py` |
| 6 | `docs/presentation_outline.md`, `notebooks/sentiment_analysis.ipynb` | |

Settings (thresholds, seed, split) are in `src/config.py`.

## Live demo

Type a comment and see each step. Guide: `docs/demo_guide.md`.

```powershell
.\.venv\Scripts\python.exe scripts\demo.py
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests
```

Tests use made-up comments in a temporary folder and never touch `data/`.
