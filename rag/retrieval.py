"""High-level RAG indexing and retrieval functions."""

from typing import Dict, List
from rag.chunking import build_feedback_chunks
from rag.vector_store import query_chunks, upsert_chunks


def create_embeddings(workspace_id: str, feedback_records: List[Dict]) -> int:
    """Chunk and index feedback records into the workspace vector store."""
    chunks = build_feedback_chunks(feedback_records)
    return upsert_chunks(workspace_id=workspace_id, chunks=chunks)


def retrieve_context(workspace_id: str, query: str, top_k: int = 6) -> List[Dict]:
    """Retrieve the most relevant feedback evidence chunks for a PM query."""
    return query_chunks(workspace_id=workspace_id, query_text=query, top_k=top_k)
