# Task 5: Comparative analysis

To be written by the group after running the pipeline. Quote numbers from the files named below.

## 1. Which method performed best?
Evidence: `method_comparison.csv`, `method_comparison.png`.
- Compare macro F1 as well as accuracy, especially if one class is common.
- If the 95% intervals overlap a lot, do not claim a clear winner.
- Does each method beat the majority baseline?

_Answer:_

## 2. Why did lexicons differ from ML?
Evidence: `misclassified_examples.csv`, `lexicon_agreement.png`, "Strongest terms" in `ml_results.txt`.
- Look for sarcasm, slang, domain words, negation, emoji, and non-English words.
- Lexicons need no training data; ML learns from your labels.

_Answer:_

## 3. What is the emotional distribution of your domain?
Evidence: `emotional_distribution.png` (human labels), `lexicon_distribution.png`.

_Answer:_

## 4. How does this relate to affective computing?
- What parts of human emotion does positive/neutral/negative miss?
- How well did humans agree (`label_agreement.txt`)? What does that mean for machines?

_Answer:_

## Limitations
- Sample of public comments, not the whole population. Add others you found.
