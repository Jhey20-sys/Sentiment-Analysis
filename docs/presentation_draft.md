# Task 6: Presentation draft

Follows the 9 sections in the Week 14 brief. Facts below come from the repo's data and outputs
(as of 2026-12-11). **[GROUP]** marks what only the group can write or decide.
The ML and comparison results were added on 2026-12-11, after the group settled the 2 tied comments.

---

## 1. Title page

- Topic selected: **[GROUP]**
- Group members: **[GROUP]**
- Course: **[GROUP]**. Confirm with the instructor: the brief's footer says *CS412 CS Elective 2 (Affective
  Computing), 1st Sem SY2026-2027*, but its submission form says *CS 413, SY 2025-2026*.
- Instructor: Love Jhoye M. Raboy, PhD (named as the brief's author)
- Section: **[GROUP]**

## 2. Introduction

**[GROUP]** Explain your domain and why sentiment analysis matters for it.

## 3. Dataset & collection process

**Source links** (`data/raw/sources.csv`):

| ID | Platform | Link | Accessed |
|---|---|---|---|
| P1 | YouTube | https://www.youtube.com/watch?v=SEnkfssZUiA | 2026-11-24 |
| P2 | YouTube | https://www.youtube.com/watch?v=EuFzKdZ58Lo | 2026-12-07 |
| P3 | Facebook | https://www.facebook.com/share/1FMJSPxorx/?mibextid=wwXIfr | 2026-12-01 |
| P4 | YouTube | https://www.youtube.com/watch?v=l34hAuvJkYk | 2026-12-01 |
| P5 | YouTube | https://www.youtube.com/watch?v=ll1RtviHbfQ | 2026-12-02 |

**Number of comments:** 1,415 unique comments after duplicates were removed. The brief asks for 1000+.
Comment dates range from 2025-12-01 to 2026-12-04. The median length is 15 words (mean 20.7, longest 147).

**Ethical steps taken.** The code enforces these:
- Only comment text, timestamp and reaction are stored in `raw_comments.csv`. There are no usernames,
  profile photos or account links.
- Member files with extra columns are rejected.
- @mentions, emails, Philippine mobile numbers and social-media links in comment text are replaced.
- Possible names are listed for a person to review.

**[GROUP]** Confirm the steps only people can do, from `docs/ethics_checklist.md`: sources were public, no one
replied or reacted, the name review was done, and personal stories were skipped.

## 4. Preprocessing techniques

Steps (`scripts/02_preprocess.py`):
1. **Cleaning:** URLs removed, lowercased, contractions expanded ("it's" → "it", "can't" → "can not"),
   long letter repeats shortened ("soooo" → "soo"), punctuation and numbers dropped. Emoji are kept as tokens.
2. **Tokenization:** splits into words and emoji.
3. **Stopword removal:** uses the NLTK English list, but **keeps negations** (no, not, never, nothing, …)
   because they flip sentiment.
4. **Lemmatization:** WordNet lemmatizer guided by part-of-speech tags ("listening" → "listen").

Effect: 29,979 tokens before stopword removal became 15,542 after. The vocabulary after cleaning has
2,777 distinct terms.

| Original | Tokenized | Cleaned (stopwords removed + lemmatized) |
|---|---|---|
| wow, so that was not a human, it is good | wow so that was not a human it is good | wow not human good |
| the way you narrate, it's like you're listening to music too. great | the way you narrate it like you are listening to music too great | way narrate like listen music great |
| that's innovation, work is faster with ai. | that innovation work is faster with ai | innovation work faster ai |
| hi the 2nd version is more amazing, it's really beautiful, everything is perfect ❤❤ | hi the nd version is more amazing it really beautiful everything is perfect ❤ ❤ | hi nd version amazing really beautiful everything perfect ❤ ❤ |

The last row shows a limitation: dropping numbers turns "2nd" into "nd".

Lexicons are given the *lightly* cleaned text (only URLs removed), because VADER reads capitals,
punctuation and emoji.

## 5. Lexicon analysis (VADER / TextBlob / AFINN)

Labels: VADER and TextBlob use positive ≥ 0.05, negative ≤ −0.05. AFINN uses positive ≥ 1, negative ≤ −1.

| Method | Negative | Neutral | Positive |
|---|---:|---:|---:|
| VADER | 391 (28%) | 290 (20%) | 734 (52%) |
| TextBlob | 208 (15%) | 483 (34%) | 724 (51%) |
| AFINN | 333 (24%) | 427 (30%) | 655 (46%) |

Chart: `outputs/figures/lexicon_distribution.png`. Also `lexicon_scores.png` and `lexicon_agreement.png`.

**Sample outputs** (`outputs/results/lexicon_results.csv`):

| Comment | VADER | TextBlob | AFINN |
|---|---|---|---|
| wow, so that was not a human, it is good | 0.772 positive | 0.267 positive | 7 positive |
| this is just the beginning. who's gonna know and how? | 0.000 neutral | 0.000 neutral | 0 neutral |
| warning: it won't stop, like a deadly virus | −0.386 negative | −0.200 negative | −2 negative |
| if the lyrics are original there is no copyright. | 0.026 neutral | 0.375 positive | −1 negative |
| it is also the people's fault why it is being supported | −0.103 negative | 0.000 neutral | 2 positive |

Agreement: all three lexicons give the same label to 743 of 1,415 comments (52.5%). Agreement by pair:
VADER–AFINN 78.4%, TextBlob–AFINN 61.6%, VADER–TextBlob 59.6%.

## 6. ML-based analysis

- TF-IDF: fitted on training comments only. It tries unigrams and unigrams+bigrams, with min_df 1 or 2.
- Logistic Regression (class-balanced) and Multinomial Naive Bayes, tuned by 5-fold cross-validation
  on macro F1. 80/20 stratified split, seed 42.
- Data: 1,415 human-labeled comments (negative 529, neutral 454, positive 432).
  - Training set: 1,129 comments. Another 3 were removed from training because, after cleaning, they were
    identical to a test comment.
  - Test set: 283 held-out comments.

**Results on the 283 test comments** (`outputs/results/ml_results.txt`):

| Model | Best settings (CV) | TF-IDF features | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---|---:|---:|---:|---:|---:|
| Logistic Regression | C=1, unigrams, min_df=1 | 2,501 | 0.618 | 0.616 | 0.618 | 0.616 |
| Naive Bayes | alpha=1.0, unigrams, min_df=2 | 1,117 | 0.597 | 0.590 | 0.588 | 0.578 |
| Majority baseline (always "negative") | | | 0.375 | 0.125 | 0.333 | 0.182 |

Per class (precision / recall / F1):

| Class (test count) | Logistic Regression | Naive Bayes |
|---|---|---|
| negative (106) | 0.707 / 0.660 / 0.683 | 0.585 / 0.783 / 0.669 |
| neutral (91) | 0.495 / 0.495 / 0.495 | 0.500 / 0.319 / 0.389 |
| positive (86) | 0.645 / 0.698 / 0.670 | 0.687 / 0.663 / 0.675 |

**Confusion matrix** (`outputs/figures/confusion_matrix.png`; rows = human label, columns = predicted):

| Logistic Regression | neg | neu | pos | | Naive Bayes | neg | neu | pos |
|---|---:|---:|---:|---|---|---:|---:|---:|
| negative | 70 | 26 | 10 | | negative | 83 | 17 | 6 |
| neutral | 23 | 45 | 23 | | neutral | 42 | 29 | 20 |
| positive | 6 | 20 | 60 | | positive | 17 | 12 | 57 |

Strongest Logistic Regression terms per class:
- **negative:** scary, sad, lose, dangerous, people, 😢, fool, many, come, ban
- **neutral:** tuktuks, youtube, say, stop, software, reality, sell, sure, need, affect
- **positive:** beautiful, good, great, ❤, hope, nice, version, sir, well, thank

## 7. Comparison & discussion

**All methods on the same 283 test comments** (`outputs/results/method_comparison.csv`,
`outputs/figures/method_comparison.png`). The 95% interval comes from bootstrapping the test set.

| Method | Accuracy | Macro F1 | 95% interval (macro F1) |
|---|---:|---:|---|
| Logistic Regression | 0.618 | 0.616 | 0.557 – 0.670 |
| AFINN | 0.594 | 0.585 | 0.530 – 0.642 |
| VADER | 0.597 | 0.583 | 0.529 – 0.645 |
| Naive Bayes | 0.597 | 0.578 | 0.522 – 0.632 |
| TextBlob | 0.534 | 0.516 | 0.456 – 0.580 |
| Majority baseline | 0.375 | 0.182 | 0.161 – 0.200 |

What the numbers show:
- Logistic Regression has the highest macro F1. Its interval overlaps heavily with AFINN, VADER and Naive Bayes,
  so this test set doesn't show a clear winner among those four.
- Every method beats the majority baseline by a wide margin.
- Neutral is the hardest class for both ML models (F1 0.495 and 0.389).
- In `misclassified_examples.csv`, 32 of the 283 test comments were labeled wrong by all 5 methods.

**Emotional distribution** (human labels, all 1,415 comments; `outputs/figures/emotional_distribution.png`):

| Negative | Neutral | Positive |
|---:|---:|---:|
| 529 (37.4%) | 454 (32.1%) | 432 (30.5%) |

The humans labeled negative most often. The lexicons labeled positive most often (46–52% of comments;
see Section 5).

- Which model is best, and what the emotional patterns mean: **[GROUP]** interpretation, using the facts above.
- Challenges: **[GROUP]**. Facts you may use:
  - Human agreement on the 100 comments all 5 members labeled: **Fleiss' kappa = 0.536** (moderate).
  - 2 comments were tied 2–2–1 and settled by discussion.
  - The lexicons agree on only about half of the comments.
  - The last two sample-output rows each got three different labels from the three lexicons.

## 8. Conclusion + relation to affective computing

**[GROUP]**

## 9. References

- Hutto, C. J., & Gilbert, E. (2014). VADER: A parsimonious rule-based model for sentiment analysis of
  social media text. *Proceedings of the International AAAI Conference on Web and Social Media (ICWSM-14)*.
- Loria, S. *TextBlob: Simplified text processing* (version 0.20.1). https://textblob.readthedocs.io
- Nielsen, F. Å. (2011). A new ANEW: Evaluation of a word list for sentiment analysis in microblogs.
  *Proceedings of the ESWC2011 Workshop on 'Making Sense of Microposts'*, CEUR Workshop Proceedings 718, 93–98.
- Bird, S., Klein, E., & Loper, E. (2009). *Natural Language Processing with Python*. O'Reilly Media.
- Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning
  Research, 12*, 2825–2830.
- Fleiss, J. L. (1971). Measuring nominal scale agreement among many raters. *Psychological Bulletin, 76*(5), 378–382.
- Data sources: the five posts listed in Section 3.
- **[GROUP]** Add any affective-computing source you cite in Section 8. A common choice is
  Picard, R. W. (1997). *Affective Computing*. MIT Press.
