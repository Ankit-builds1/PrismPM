"""Tests for preprocessing: PII redaction, customer-aware deduplication, and validation."""

from preprocessing.cleaning import preprocess_records
from preprocessing.pii_redaction import redact_pii


def test_pii_redaction():
    text = "Contact me at alice@example.com or 415-555-0192 from IP 192.168.1.10."
    redacted, changed = redact_pii(text)
    assert changed is True
    assert "alice@example.com" not in redacted
    assert "415-555-0192" not in redacted
    assert "192.168.1.10" not in redacted
    assert "[EMAIL_REDACTED]" in redacted
    assert "[PHONE_REDACTED]" in redacted
    assert "[IP_REDACTED]" in redacted


def test_customer_aware_deduplication():
    raw = [
        {"customer_id": "c1", "feedback_text": "SSO login fails every morning!", "source": "app_store"},
        {"customer_id": "c1", "feedback_text": "SSO login fails every morning!", "source": "app_store"},
        {"customer_id": "c2", "feedback_text": "SSO login fails every morning!", "source": "app_store"},
        {"customer_id": "c3", "feedback_text": "ok", "source": "web"},  # invalid (<5 chars)
        {"customer_id": "c4", "feedback_text": "https://spam.example.com", "source": "web"},  # invalid URL-only
    ]
    cleaned, stats = preprocess_records(raw)
    assert stats["invalid_count"] == 2
    assert stats["duplicate_count"] == 1  # only c1's repeat is a duplicate
    assert stats["ingested_count"] == 2  # c1 and c2 both preserved!
    non_dups = [r for r in cleaned if not r["is_duplicate"]]
    assert {r["customer_id"] for r in non_dups} == {"c1", "c2"}
