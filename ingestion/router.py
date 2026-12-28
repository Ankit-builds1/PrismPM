"""Unified file ingestion router dispatching by file extension."""

from typing import Dict, List
from ingestion.csv_loader import load_csv_bytes
from ingestion.docx_loader import load_docx_bytes
from ingestion.excel_loader import load_excel_bytes
from ingestion.json_loader import load_json_bytes
from ingestion.pdf_loader import load_pdf_bytes


def extract_records_from_file(filename: str, content: bytes) -> List[Dict]:
    lower = filename.lower()
    if lower.endswith(".csv"):
        return load_csv_bytes(content)
    if lower.endswith((".xlsx", ".xls")):
        return load_excel_bytes(content)
    if lower.endswith(".pdf"):
        return load_pdf_bytes(content)
    if lower.endswith(".docx"):
        return load_docx_bytes(content)
    if lower.endswith(".json"):
        return load_json_bytes(content)
    if lower.endswith(".txt"):
        lines = [ln.strip() for ln in content.decode("utf-8", errors="ignore").splitlines() if len(ln.strip()) >= 15]
        return [{"customer_id": None, "feedback_text": ln, "source": "txt", "rating": None, "created_at": None} for ln in lines]
    raise ValueError(f"Unsupported file format: {filename}. Supported: CSV, XLSX, PDF, DOCX, JSON, TXT.")
