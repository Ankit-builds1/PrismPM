"""Text normalization utilities."""

import re

WHITESPACE_RE = re.compile(r"\s+")
PUNCT_REPEAT_RE = re.compile(r"([!?.,])\1{2,}")


def normalize_text(text: str) -> str:
    """Clean whitespace and excessive punctuation while preserving readability."""
    if not text:
        return ""
    cleaned = text.strip()
    cleaned = PUNCT_REPEAT_RE.sub(r"\1", cleaned)
    cleaned = WHITESPACE_RE.sub(" ", cleaned)
    return cleaned


def comparison_key(text: str) -> str:
    """Lowercase alphanumeric key used for duplicate comparison."""
    norm = normalize_text(text).lower()
    return re.sub(r"[^a-z0-9\s]", "", norm).strip()
