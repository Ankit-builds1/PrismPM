"""JSON feedback loader."""

import json
from typing import Dict, List


def load_json_bytes(content: bytes, default_source: str = "json") -> List[Dict]:
    data = json.loads(content.decode("utf-8"))
    if isinstance(data, dict):
        data = data.get("feedback") or data.get("records") or data.get("items") or [data]
    if not isinstance(data, list):
        raise ValueError("JSON must be a list of feedback objects or contain a 'feedback'/'records' list")

    records: List[Dict] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        text = item.get("feedback_text") or item.get("text") or item.get("feedback") or item.get("comment") or ""
        records.append(
            {
                "customer_id": item.get("customer_id") or item.get("user_id"),
                "feedback_text": str(text),
                "source": item.get("source") or default_source,
                "rating": item.get("rating"),
                "created_at": item.get("created_at") or item.get("date"),
            }
        )
    return records
