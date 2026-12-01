"""Task 2: cleaning, tokenization, stopword removal and lemmatization."""
import re
import unicodedata
from functools import lru_cache

from src.anonymize import PLACEHOLDER
from src.config import NotReady

URL = re.compile(r"(?:https?://|www\.)\S+", re.I)
NEGATIONS = {"no", "nor", "not", "never", "none", "nothing", "neither", "without", "against"}

_AUX = r"(do|does|did|is|are|was|were|could|would|should|has|have|had|must|need)"
_CONTRACTIONS = [
    (r"\b(?:can't|cant|cannot)\b", "can not"),
    (r"\b(?:won't|wont)\b", "will not"),
    (r"\bain't\b", "is not"),
    (rf"\b{_AUX}n'?t\b", r"\1 not"),
    (r"'re\b", " are"), (r"'ve\b", " have"), (r"'ll\b", " will"),
    (r"'m\b", " am"), (r"'d\b", " would"), (r"'s\b", ""),
]


def light_clean(text):
    """For lexicons: VADER reads capitals, punctuation and emoji, so they stay."""
    text = PLACEHOLDER.sub(" ", URL.sub(" ", text))
    return re.sub(r"\s+", " ", text).strip()


def normalize(text):
    text = light_clean(text).replace("’", "'").lower()
    for pattern, replacement in _CONTRACTIONS:
        text = re.sub(pattern, replacement, text)
    return re.sub(r"([^\W\d_])\1{2,}", r"\1\1", text)  # soooo -> soo


def _is_emoji(char):
    return unicodedata.category(char) == "So"


def tokenize(text):
    """Words and emoji. Punctuation and numbers are dropped."""
    spaced = "".join(f" {c} " if _is_emoji(c) else c for c in text)
    return [t for part in spaced.split()
            for t in ([part] if _is_emoji(part[0]) else re.findall(r"[^\W\d_]+", part))]


@lru_cache(maxsize=1)
def _nltk_tools():
    from nltk import pos_tag
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    try:
        stops = set(stopwords.words("english")) - NEGATIONS
        lemmatizer = WordNetLemmatizer()
        lemmatizer.lemmatize("test")
        pos_tag(["test"])
    except LookupError:
        raise NotReady("NLTK data is missing. Run scripts/00_setup.py first.") from None
    return pos_tag, stops, lemmatizer


_WORDNET_POS = {"N": "n", "V": "v", "J": "a", "R": "r"}


def lemmas(text):
    """Full pipeline: normalize, tokenize, remove stopwords, lemmatize."""
    tokens = tokenize(normalize(text))
    if not tokens:
        return []
    pos_tag, stops, lemmatizer = _nltk_tools()
    result = []
    for token, tag in pos_tag(tokens):  # tag before removing stopwords: context helps
        if token in stops:
            continue
        pos = _WORDNET_POS.get(tag[0])
        keep = _is_emoji(token[0]) or token in NEGATIONS or pos is None
        result.append(token if keep else lemmatizer.lemmatize(token, pos))
    return result
