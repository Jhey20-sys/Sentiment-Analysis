# Pipeline run report

## Update 3: Ties settled, ML and comparison finished (2026-12-11)

### Done
- Entered the group's tie decisions in `data/labels/adjudication.csv`:
  - `c_9d353d31268f` → **neutral**
  - `c_2837590afd76` → **negative**
- Ran steps 04, 06 and 07. They finished without errors.
- Ran the notebook in place. Every code cell has output and there are no errors.
- Filled in the ML and comparison results in `docs/presentation_draft.md` (sections 6 and 7).

### Labels (step 04, `label_agreement.txt`)
1,415 comments are labeled: **negative 529 (37.4%), neutral 454 (32.1%), positive 432 (30.5%)**.
Fleiss' kappa on the 100 comments all 5 members labeled is **0.536**. 2 ties were settled by discussion.

### ML results (step 06, `ml_results.txt`)
The test set is 283 comments, stratified, seed 42. The training set is 1,129 comments; another 3 were
removed from training because, after cleaning, they were identical to a test comment.

| Model | Accuracy | Macro P | Macro R | Macro F1 | CV macro F1 |
|---|---:|---:|---:|---:|---:|
| Logistic Regression (C=1, unigrams) | 0.618 | 0.616 | 0.618 | 0.616 | 0.595 |
| Naive Bayes (alpha=1.0, unigrams, min_df=2) | 0.597 | 0.590 | 0.588 | 0.578 | 0.576 |
| Majority baseline | 0.375 | 0.125 | 0.333 | 0.182 | |

Neutral is the weakest class for both models: F1 is 0.495 for Logistic Regression and 0.389 for Naive Bayes.
Naive Bayes labels many neutral comments as negative: 42 of the 91 neutral test comments.
Confusion matrices: `outputs/figures/confusion_matrix.png`.

### Comparison (step 07, `method_comparison.csv`)

| Method | Accuracy | Macro F1 | 95% interval |
|---|---:|---:|---|
| Logistic Regression | 0.618 | 0.616 | 0.557 – 0.670 |
| AFINN | 0.594 | 0.585 | 0.530 – 0.642 |
| VADER | 0.597 | 0.583 | 0.529 – 0.645 |
| Naive Bayes | 0.597 | 0.578 | 0.522 – 0.632 |
| TextBlob | 0.534 | 0.516 | 0.456 – 0.580 |
| Majority baseline | 0.375 | 0.182 | 0.161 – 0.200 |

- Logistic Regression scores highest, but its interval overlaps with AFINN, VADER and Naive Bayes.
- All methods beat the baseline.
- Humans labeled negative most often; the lexicons labeled positive most often (46–52%).

New files: `labels.csv`, `label_agreement.txt`, `ml_results.txt`, `test_predictions.csv`,
`method_comparison.csv`, `misclassified_examples.csv`, `confusion_matrix.png`, `method_comparison.png`,
`emotional_distribution.png`.

### Updated checklist
- T4 is ✅ done.
- T5 data is ✅ done.
- The notebook is ✅ done.
- Still for the group: the T5 written answers (`docs/comparative_analysis.md`), presentation sections 1, 2 and 8,
  the interpretation in section 7, the submission form, the ethics confirmations, and the group-size question
  (the brief says 4 members; the repo has 5). See Update 2.

## Update 2: Requirements from the Week 14 brief and project status (2026-12-11)

### What the brief asks for

**No deadline is stated in the PDF.** Requirements:

- **Group:** 4 members. Every member collects comments, interprets and analyzes, writes insights and
  reflections, and presents.
- **Data:** short public comments from Facebook, YouTube, Twitter or TikTok in one domain. The introduction
  says 500+; Task 1 says **1000+**.
- **Ethics:** public sources only. Store only comment text, timestamp and reaction (optional); never
  usernames, photos, account links or personal info. Do not engage with posts. Take extra care with
  sensitive topics. Use only the allowed methods (manual copying, export tools, permitted scraping).

| Task | Required work | Deliverable |
|---|---|---|
| 1 Data collection | 1000+ comments | `raw_comments.csv` (text only, no names) |
| 2 Preprocessing | cleaning (punctuation, URLs), tokenization, stopword removal, lemmatization | `cleaned_comments.csv` |
| 3 Lexicon | at least 2 of VADER/TextBlob/AFINN; polarity scores; pos/neg/neu labels | `lexicon_results.csv`, summary charts |
| 4 ML | TF-IDF + Logistic Regression / Naive Bayes; accuracy, precision, recall, F1, confusion matrix | `ml_results.txt`, `confusion_matrix.png` |
| 5 Comparative analysis | best method? why lexicons differ from ML? emotional distribution? relation to affective computing? | written answers |
| 6 Final presentation | 1 Title page (members, course, instructor, section, topic) · 2 Introduction · 3 Dataset & collection (source links, ethical steps, count) · 4 Preprocessing (screenshots/summaries) · 5 Lexicon analysis (sample outputs, distribution chart) · 6 ML (TF-IDF, LR/NB results, confusion matrix) · 7 Comparison & discussion (best model, emotional patterns, challenges) · 8 Conclusion + affective computing · 9 References | presentation |
| Form | Laboratory Manual Submission Form: Sem/SY, Topic, Week No(s), Date, Name, Course & Section | form |

### Checklist

| Item | Status | Notes |
|---|---|---|
| T1 `raw_comments.csv`, 1000+ comments | ✅ Done | 1,415 unique comments. Columns: id, text, timestamp, reaction. |
| T1 Ethics | 🟡 Partly | The code handles identifier columns, @mentions, emails, phone numbers and links. People must confirm the rest (see below). |
| T2 `cleaned_comments.csv` (all 4 steps) | ✅ Done | |
| T3 `lexicon_results.csv`: 3 lexicons, scores and labels | ✅ Done | |
| T3 Summary charts | ✅ Done | `lexicon_distribution.png`, `lexicon_scores.png`, `lexicon_agreement.png` |
| T4 `ml_results.txt`, `confusion_matrix.png` | ⛔ Missing (blocked) | Needs the 2 tied labels. The code is ready. |
| T5 Comparison data (`method_comparison.csv`/`.png`, `emotional_distribution.png`, `misclassified_examples.csv`) | ⛔ Missing (blocked) | Same block as T4 |
| T5 Written answers (`docs/comparative_analysis.md`) | ⛔ Missing | The group writes these after T4 and T5 run |
| T6 Presentation | 🟡 Partly | `docs/presentation_draft.md` is **new**: sections 3, 4, 5 and 9 are filled from the data, sections 6 and 7 are partly filled, and sections 1, 2 and 8 are left to the group |
| T6 Notebook (`notebooks/sentiment_analysis.ipynb`) | 🟡 Partly | The code is written, but most cells have no saved output yet. Run All after T4 and T5. |
| Submission form (`docs/submission_form.md`) | 🟡 Partly | Week 14 is filled in. Names, section, topic and date are not. |
| Label agreement (`label_agreement.txt`) | ⛔ Missing (blocked) | Written by step 04. Fleiss' kappa is already known: **0.536**. |

### What I did

1. Read the brief (above).
2. Ran the test suite on the Python 3.14 venv: **24 passed**.
3. Computed figures from the existing files without changing them: dataset size, dates and lengths, token
   counts before and after preprocessing, lexicon agreement, and Fleiss' kappa on the 100 shared comments
   (0.536). The kappa doesn't depend on how the ties are settled.
4. Wrote **`docs/presentation_draft.md`**. It covers the source table, comment count, ethical steps the code
   enforces, preprocessing steps with before/after examples, lexicon counts with sample outputs, the ML
   method description and references. Gaps are marked **[GROUP]** or **[AFTER TIES]**.

I did **not** fill in `adjudication.csv` or edit any label sheet or comment text. I did not run ML on
provisional labels, because results that leave out the group's tie decisions would not be the real
deliverable.

### Needs the group (not made up)

1. **Settle the 2 tied comments** in `data/labels/adjudication.csv` (listed below). Then run steps 04, 06 and
   07 and the notebook. That finishes T4 and fills the T5 data.
2. **Group size:** the brief says groups have **4 members**, but this repo has **5** member files and label
   sheets. Confirm with the instructor if needed.
3. **Title page:** topic, member names, section and course code. The brief's footer says CS412 SY2026-2027;
   its form says CS 413 SY2025-2026.
4. **Written parts:** introduction (domain and why sentiment analysis matters), all four T5 answers,
   challenges, conclusion and relation to affective computing, and individual reflections.
5. **Ethics confirmations** in `docs/ethics_checklist.md`:
   - every source was public; in particular, check that the Facebook share link (P3) is a public post
   - no one engaged with the posts
   - the possible-names review was done (that file isn't on this computer)
   - personal stories were skipped
6. **Submission form:** names, course & section, topic, date.
7. **Presentation format** (slides or another format). The brief doesn't specify one.

---

## Update 1: Pipeline run

**Date:** 2026-12-11
**Status:** Stopped at step 04 (merge labels). 2 tied comments are waiting for the group to decide.

## What was run

1. `git pull`: already up to date (latest commit `c695892`).
2. One-time setup: there was no `.venv`, so it was created. The README asks for Python 3.13, but only
   **3.14.2** is installed on this computer, so the venv uses 3.14. Every pinned requirement installed
   without errors. `00_setup.py` downloaded the NLTK data and created five **empty** member templates in
   `data/raw/members/`. The real member files are gitignored and not on this computer.
3. `scripts\run_all.py` **stopped at step 01** (exit code 2): *"No comments yet."* The member files are empty
   here, so nothing could be merged. Nothing was overwritten.
4. The committed `data/raw/raw_comments.csv` (1415 comments) is already merged, so the remaining steps were
   run one at a time, in the same order as `run_all.py`:

| Step | Result |
|---|---|
| 02_preprocess | 1415 comments cleaned; 0 empty after cleaning. Output is the same as the committed `cleaned_comments.csv`. |
| 05_lexicon | `lexicon_results.csv` and 3 figures written (see below) |
| 03_make_label_sheets | Sheets already cover every comment, so nothing changed |
| 04_merge_labels | **STOPPED**: 2 comments are tied. `data/labels/adjudication.csv` was created. |
| 06_ml, 07_compare | Not run (they need `labels.csv` from step 04) |

## Lexicon results (Task 3)

| Method | Negative | Neutral | Positive |
|---|---:|---:|---:|
| VADER | 391 | 290 | 734 |
| TextBlob | 208 | 483 | 724 |
| AFINN | 333 | 427 | 655 |

Figures: `outputs/figures/lexicon_distribution.png`, `lexicon_scores.png`, `lexicon_agreement.png`.
Per-comment scores: `outputs/results/lexicon_results.csv`.

All three methods label positive most often. VADER labels the fewest comments neutral and the most
negative. TextBlob labels the most comments neutral.

## Tied comments (for the group to decide)

`adjudication.csv` was **left blank on purpose**. The group decides these together.

| comment_id | Comment | Votes (5 members) |
|---|---|---|
| c_9d353d31268f | before, songs were pirated, now it is ai 😂 | neutral ×2, positive ×2, negative ×1 |
| c_2837590afd76 | the day will come when will smith's movie i am legend will come true | neutral ×2, negative ×2, positive ×1 |

## Next steps

1. Agree on a label for each tied comment and type it in the `label` column of
   `data/labels/adjudication.csv` (`negative`, `neutral` or `positive`). Save it as **CSV UTF-8**.
2. Rerun the steps from 04 onward. `run_all.py` stops at step 01 on any computer without the member
   files, so run them one at a time:
   ```powershell
   .\.venv\Scripts\python.exe scripts\04_merge_labels.py
   .\.venv\Scripts\python.exe scripts\06_ml.py
   .\.venv\Scripts\python.exe scripts\07_compare.py
   ```
   Step 04 will also write Fleiss' kappa to `outputs/results/label_agreement.txt`.
