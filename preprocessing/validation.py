"""Record validation and spam/invalid record filtering."""

import re
from datetime import datetime
from typing import Any, Dict, Optional, Tuple

URL_ONLY_RE = re.compile(r"^\s*https?://\S+\s*$", re.IGNORECASE)


def parse_rating(value: Any) -> Optional[int]:
    if value is None or value == "":
        return None
    try:
        r = int(float(value))
        return r if 1 <= r <= 5 else None
    except (ValueError, TypeError):
        return None


def parse_datetime(value: Any) -> Optional[datetime]:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value
    s = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%m/%d/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def validate_record(rec: Dict) -> Tuple[bool, str]:
    """Validate a single feedback record. Returns (is_valid, reason)."""
    text = str(rec.get("feedback_text") or "").strip()
    if len(text) < 5:
        return False, "Text too short (< 5 characters)"
    if not any(ch.isalpha() for ch in text):
        return False, "No alphabetic content"
    if URL_ONLY_RE.match(text):
        return False, "URL-only spam"
    return True, "ok"
