# Labeling guide

Type exactly one of `positive`, `neutral`, `negative` in the `label` column for every row.
Do not change `comment_id`.

| Label | Use when the writer expresses | Example |
|---|---|---|
| positive | approval, happiness, gratitude, support, hope | "Finally, fast service!" |
| negative | disapproval, anger, sadness, fear, complaint | "Still no update after a week" |
| neutral | facts, questions, tagging, or no clear feeling | "What time does it open?" |

Rules for difficult cases:
- Label the **writer's feeling**, not whether the topic is good or bad.
- **Sarcasm:** label what is meant. "Great, another delay" is negative.
- **Mixed:** use the stronger feeling. If truly balanced, neutral.
- **Emoji** count as part of the meaning.
- A question that is really a complaint is negative.
- Do not use your own opinion of the topic.

Work alone. Some comments go to all four members to measure agreement (Fleiss' kappa), so
discussing them would spoil the result. Do not look at `lexicon_results.csv` while labeling.
Before starting, agree on 10 practice comments that are not in the dataset.
