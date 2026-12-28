"""Text chunking utilities with metadata preservation."""

from typing import Dict, List


def chunk_text(text: str, chunk_size: int = 450, overlap: int = 60) -> List[str]:
    """Split long text into overlapping character chunks."""
    text = (text or "").strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


def build_feedback_chunks(records: List[Dict]) -> List[Dict]:
    """Convert feedback records into indexable chunk dicts with traceability metadata."""
    out: List[Dict] = []
    for rec in records:
        text = rec.get("feedback_text", "")
        for idx, piece in enumerate(chunk_text(text)):
            out.append(
                {
                    "chunk_id": f"{rec['feedback_id']}__{idx}",
                    "text": piece,
                    "metadata": {
                        "feedback_id": str(rec["feedback_id"]),
                        "workspace_id": str(rec["workspace_id"]),
                        "source": str(rec.get("source") or "unknown"),
                        "customer_id": str(rec.get("customer_id") or "anonymous"),
                    },
                }
            )
    return out
