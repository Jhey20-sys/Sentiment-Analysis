"""Remove personal identifiers from comments (ethics rule 2 of the brief)."""
import hashlib
import re

PLACEHOLDER = re.compile(r"\[(?:USER|LINK|EMAIL|PHONE)\]")

_SOCIAL = (r"(?:facebook|fb|instagram|twitter|x|tiktok|youtube|youtu|threads|linkedin|t|m)"
           r"\.(?:com|me|be|net)")
# Order matters: links and emails contain '@', so they go before mentions.
_RULES = [
    (re.compile(rf"(?:https?://)?(?:[\w-]+\.)*\b{_SOCIAL}/\S+", re.I), "[LINK]"),
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[EMAIL]"),
    (re.compile(r"(?<![\w@])@[\w.-]*\w"), "[USER]"),
    (re.compile(r"(?<!\d)(?:\+?63|0)[\s-]?9\d{2}[\s-]?\d{3}[\s-]?\d{4}(?!\d)"), "[PHONE]"),
]

_NAME_LIKE = re.compile(r"\b[A-ZÑ][a-zñ]+(?:\s+(?:[A-ZÑ]\.?|[A-ZÑ][a-zñ]+)){1,3}\b")


def scrub(text):
    for pattern, replacement in _RULES:
        text = pattern.sub(replacement, text)
    return re.sub(r"\s+", " ", text).strip()


def dedup_key(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def comment_id(text):
    """Derived from the text, so adding comments later never changes existing ids."""
    return "c_" + hashlib.sha1(dedup_key(text).encode("utf-8")).hexdigest()[:12]


def possible_names(text):
    """Capitalized word runs that might be names. A prompt for human review only."""
    return [m.group(0) for m in _NAME_LIKE.finditer(text)]
