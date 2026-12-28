"""Customer-aware duplicate detection."""

from typing import Dict, List, Optional, Set, Tuple
from preprocessing.normalization import comparison_key


def mark_duplicates(
    records: List[Dict],
    existing_customer_keys: Optional[Set[Tuple[str, str]]] = None,
) -> Tuple[List[Dict], int]:
    """
    Mark duplicate records while preserving identical feedback from *different* customers.

    A record is only considered a duplicate if the same customer_id (or anonymous+source)
    submitted the exact same normalized text.
    """
    seen: Set[Tuple[str, str]] = set(existing_customer_keys or set())
    dup_count = 0

    for rec in records:
        cid = (rec.get("customer_id") or f"anon:{rec.get('source', 'unknown')}").strip().lower()
        key = comparison_key(rec.get("cleaned_text") or rec.get("feedback_text", ""))
        composite = (cid, key)
        if composite in seen:
            rec["is_duplicate"] = True
            dup_count += 1
        else:
            rec["is_duplicate"] = False
            seen.add(composite)

    return records, dup_count
