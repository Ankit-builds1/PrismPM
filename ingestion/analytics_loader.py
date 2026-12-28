"""Product analytics CSV/JSON loader."""

import io
import json
from typing import Dict, List
import pandas as pd


def load_analytics_bytes(filename: str, content: bytes) -> List[Dict]:
    lower = filename.lower()
    if lower.endswith(".json"):
        data = json.loads(content.decode("utf-8"))
        if isinstance(data, dict):
            data = data.get("metrics") or [data]
        return [
            {
                "metric_name": str(item["metric_name"]),
                "metric_value": float(item["metric_value"]),
                "unit": item.get("unit"),
                "segment": item.get("segment"),
                "period": item.get("period"),
                "related_theme": item.get("related_theme"),
            }
            for item in data
        ]

    df = pd.read_csv(io.BytesIO(content)) if lower.endswith(".csv") else pd.read_excel(io.BytesIO(content))
    records: List[Dict] = []
    for _, row in df.iterrows():
        records.append(
            {
                "metric_name": str(row["metric_name"]),
                "metric_value": float(row["metric_value"]),
                "unit": None if "unit" not in df.columns or pd.isna(row.get("unit")) else str(row["unit"]),
                "segment": None if "segment" not in df.columns or pd.isna(row.get("segment")) else str(row["segment"]),
                "period": None if "period" not in df.columns or pd.isna(row.get("period")) else str(row["period"]),
                "related_theme": None if "related_theme" not in df.columns or pd.isna(row.get("related_theme")) else str(row["related_theme"]),
            }
        )
    return records
