"""Task 3: VADER, TextBlob and AFINN scores."""
from functools import lru_cache

from src.config import THRESHOLDS


@lru_cache(maxsize=1)
def _scorers():
    from afinn import Afinn
    from textblob import TextBlob
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    vader, afinn = SentimentIntensityAnalyzer(), Afinn(emoticons=True)
    return {
        "vader": lambda t: vader.polarity_scores(t)["compound"],
        "textblob": lambda t: TextBlob(t).sentiment.polarity,
        "afinn": lambda t: afinn.score(t),
    }


def score(text, lexicon):
    return _scorers()[lexicon](text)


def to_label(value, lexicon):
    lower, upper = THRESHOLDS[lexicon]
    if value >= upper:
        return "positive"
    return "negative" if value <= lower else "neutral"
