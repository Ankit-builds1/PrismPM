"""CSV feedback loader with flexible column mapping."""

import io
from typing import Dict, List
import pandas as pd

TEXT_CANDIDATES = ("feedback_text", "text", "feedback", "comment", "review", "issue", "body", "message", "description")
CUSTOMER_CANDIDATES = ("customer_id", "user_id", "account_id", "customer", "author", "email")
SOURCE_CANDIDATES = ("source", "channel", "platform", "origin")
RATING_CANDIDATES = ("rating", "score", "stars")
DATE_CANDIDATES = ("created_at", "date", "timestamp", "submitted_at")


def _find_col(columns: List[str], candidates: tuple) -> str:
    lower_map = {c.lower().strip(): c for c in columns}
    for cand in candidates:
        if cand in lower_map:
            return lower_map[cand]
    return ""


def dataframe_to_records(df: pd.DataFrame, default_source: str = "csv") -> List[Dict]:
    """Normalize a pandas DataFrame into standard raw feedback dicts."""
    if df.empty:
        return []

    cols = list(df.columns)
    text_col = _find_col(cols, TEXT_CANDIDATES)
    if not text_col:
        raise ValueError(f"Could not find a feedback text column. Found columns: {cols}")

    cust_col = _find_col(cols, CUSTOMER_CANDIDATES)
    src_col = _find_col(cols, SOURCE_CANDIDATES)
    rating_col = _find_col(cols, RATING_CANDIDATES)
    date_col = _find_col(cols, DATE_CANDIDATES)

    records: List[Dict] = []
    for _, row in df.iterrows():
        raw_text = row.get(text_col)
        if pd.isna(raw_text):
            raw_text = ""
        records.append(
            {
                "customer_id": None if not cust_col or pd.isna(row.get(cust_col)) else str(row.get(cust_col)),
                "feedback_text": str(raw_text),
                "source": default_source if not src_col or pd.isna(row.get(src_col)) else str(row.get(src_col)),
                "rating": None if not rating_col or pd.isna(row.get(rating_col)) else row.get(rating_col),
                "created_at": None if not date_col or pd.isna(row.get(date_col)) else row.get(date_col),
            }
        )
    return records


def load_csv_bytes(content: bytes, default_source: str = "csv") -> List[Dict]:
    df = pd.read_csv(io.BytesIO(content))
    return dataframe_to_records(df, default_source=default_source)
