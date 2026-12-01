"""Agreement between the members' labels."""
from collections import Counter

from src.config import LABELS


def fleiss_kappa(rows):
    """rows: one list of labels per comment, same number of raters each."""
    if not rows:
        return None
    n = len(rows[0])
    if n < 2 or any(len(r) != n for r in rows):
        raise ValueError("Every comment needs the same number (2+) of labels.")
    counts = [Counter(r) for r in rows]
    observed = sum((sum(v * v for v in c.values()) - n) / (n * (n - 1)) for c in counts) / len(rows)
    expected = sum((sum(c[label] for c in counts) / (len(rows) * n)) ** 2 for label in LABELS)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def majority(labels):
    """Most common label, or None when the top labels tie."""
    ranked = Counter(labels).most_common()
    if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
        return None
    return ranked[0][0]
