"""Excel (.xlsx / .xls) feedback loader."""

import io
from typing import Dict, List
import pandas as pd
from ingestion.csv_loader import dataframe_to_records


def load_excel_bytes(content: bytes, default_source: str = "excel") -> List[Dict]:
    df = pd.read_excel(io.BytesIO(content))
    return dataframe_to_records(df, default_source=default_source)
