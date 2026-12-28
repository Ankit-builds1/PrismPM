"""End-to-end preprocessing pipeline for incoming feedback records."""

from typing import Dict, List, Optional, Set, Tuple
from preprocessing.duplicates import mark_duplicates
from preprocessing.normalization import normalize_text
from preprocessing.pii_redaction import redact_pii
from preprocessing.validation import parse_datetime, parse_rating, validate_record


def clean_text(text: str) -> Tuple[str, bool]:
    """Redact PII and normalize a single feedback string."""
    redacted, was_redacted = redact_pii(text)
    return normalize_text(redacted), was_redacted


def preprocess_records(
    raw_records: List[Dict],
    existing_customer_keys: Optional[Set[Tuple[str, str]]] = None,
) -> Tuple[List[Dict], Dict]:
    """
    Validate, redact PII, normalize, and deduplicate a batch of feedback records.
    Returns (valid_records, stats_dict).
    """
    valid_records: List[Dict] = []
    invalid_count = 0
    pii_redacted_count = 0
    warnings: List[str] = []

    for idx, raw in enumerate(raw_records):
        is_valid, reason = validate_record(raw)
        if not is_valid:
            invalid_count += 1
            if len(warnings) < 10:
                warnings.append(f"Row {idx + 1} skipped: {reason}")
            continue

        cleaned, was_redacted = clean_text(str(raw["feedback_text"]))
        if was_redacted:
            pii_redacted_count += 1

        valid_records.append(
            {
                "customer_id": str(raw["customer_id"]).strip() if raw.get("customer_id") else None,
                "feedback_text": cleaned,  # Store PII-redacted text as primary text for privacy
                "cleaned_text": cleaned.lower(),
                "source": str(raw.get("source") or "upload").strip(),
                "rating": parse_rating(raw.get("rating")),
                "created_at": parse_datetime(raw.get("created_at")),
                "pii_redacted": was_redacted,
            }
        )

    deduped, duplicate_count = mark_duplicates(valid_records, existing_customer_keys=existing_customer_keys)

    stats = {
        "total_rows": len(raw_records),
        "valid_count": len(deduped),
        "ingested_count": len(deduped) - duplicate_count,
        "duplicate_count": duplicate_count,
        "invalid_count": invalid_count,
        "pii_redacted_count": pii_redacted_count,
        "warnings": warnings,
    }
    return deduped, stats
