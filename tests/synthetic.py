"""Made-up comments for testing only. Never copy these into data/."""
import random

WORDS = {
    "positive": ["great", "excellent", "helpful", "amazing", "wonderful", "fast"],
    "negative": ["terrible", "slow", "awful", "useless", "disappointing", "rude"],
    "neutral": ["scheduled", "located", "announced", "printed", "listed", "posted"],
}
THINGS = ["library", "enrollment", "canteen", "portal", "registrar", "wifi", "classroom", "guard"]
ENDINGS = ["", "!", " today", " this week", " again \U0001F60A", ", really"]


def comments():
    """240 unique (text, true label) pairs, shuffled."""
    rows = []
    for label, words in WORDS.items():
        options = [f"The {t} is {w}{e}" for w in words for t in THINGS for e in ENDINGS]
        rows += [(text, label) for text in random.Random(1).sample(options, 80)]
    random.Random(2).shuffle(rows)
    return rows
