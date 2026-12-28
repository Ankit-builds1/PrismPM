"""Embedding provider with Gemini, OpenAI, and deterministic local fallback."""

import hashlib
import math
import re
from typing import List
from backend.config import GEMINI_API_KEY, OPENAI_API_KEY

LOCAL_DIM = 256
TOKEN_RE = re.compile(r"[a-z0-9]+")


def _local_hash_embedding(text: str, dim: int = LOCAL_DIM) -> List[float]:
    """Deterministic bag-of-words + bigram hashed embedding (normalized L2)."""
    vec = [0.0] * dim
    tokens = TOKEN_RE.findall((text or "").lower())
    if not tokens:
        return vec
    for tok in tokens:
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
        vec[h % dim] += 1.0
    for i in range(len(tokens) - 1):
        bg = f"{tokens[i]}_{tokens[i+1]}"
        h = int(hashlib.md5(bg.encode("utf-8")).hexdigest(), 16)
        vec[h % dim] += 0.7
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Generate embeddings using Gemini API, OpenAI API, or local deterministic fallback."""
    if not texts:
        return []

    if GEMINI_API_KEY:
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            res = genai.embed_content(model="models/text-embedding-004", content=texts)
            emb = res.get("embedding")
            if emb and isinstance(emb[0], list):
                return emb
        except Exception:
            pass

    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            resp = client.embeddings.create(model="text-embedding-3-small", input=texts)
            return [item.embedding for item in resp.data]
        except Exception:
            pass

    return [_local_hash_embedding(t) for t in texts]
