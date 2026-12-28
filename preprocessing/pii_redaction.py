"""PII redaction utilities to protect customer privacy in feedback and transcripts."""

import re
from typing import Tuple

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}(?!\d)")
# Indian mobiles: optional +91 / 0091 / 0 prefix, then 10 digits starting 6-9, often written 5+5.
IN_PHONE_RE = re.compile(r"(?<!\d)(?:(?:\+|00)?91[\s.-]?|0)?[6-9]\d{4}[\s.-]?\d{5}(?!\d)")
SSN_OR_CARD_RE = re.compile(r"\b(?:\d{3}-\d{2}-\d{4}|\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4})\b")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")


def redact_pii(text: str) -> Tuple[str, bool]:
    """Redact common PII patterns from text and return (redacted_text, was_redacted)."""
    if not text:
        return text, False

    original = text
    text = EMAIL_RE.sub("[EMAIL_REDACTED]", text)
    text = SSN_OR_CARD_RE.sub("[ID_REDACTED]", text)
    text = IN_PHONE_RE.sub("[PHONE_REDACTED]", text)
    text = PHONE_RE.sub("[PHONE_REDACTED]", text)
    text = IP_RE.sub("[IP_REDACTED]", text)

    return text, (text != original)
