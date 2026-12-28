"""Sentiment Analysis Agent."""

import re
from typing import Dict, Optional

POSITIVE_WORDS = {
    "love", "great", "amazing", "awesome", "helpful", "clean", "modern", "fast",
    "intuitive", "best", "solved", "easy", "clear", "good", "excellent", "smooth",
}
NEGATIVE_WORDS = {
    "fail", "fails", "failed", "broken", "crash", "crashes", "slow", "painfully",
    "timeout", "times", "error", "blocked", "frustrating", "hangs", "lag", "degraded",
    "missing", "confusing", "wrong", "double", "refund", "locked", "cannot", "cant",
    "unable", "bug", "issue", "problem", "noisy", "outdated", "lacks", "worst",
}
REQUEST_WORDS = {"please", "add", "need", "would", "wish", "want", "build", "support"}
TOKEN_RE = re.compile(r"[a-z0-9']+")


def analyze_sentiment(text: str, rating: Optional[int] = None) -> Dict:
    """
    Classify feedback sentiment into positive, negative, or neutral with a score in [-1, 1].
    Combines lexical cues, negation awareness, and explicit star rating when available.
    """
    tokens = TOKEN_RE.findall((text or "").lower())
    pos_hits = 0
    neg_hits = 0

    for i, tok in enumerate(tokens):
        negated = i > 0 and tokens[i - 1] in {"not", "no", "never", "cannot", "cant", "isnt", "wasnt"}
        if tok in POSITIVE_WORDS:
            if negated:
                neg_hits += 1
            else:
                pos_hits += 1
        elif tok in NEGATIVE_WORDS:
            if negated:
                pos_hits += 0.5
            else:
                neg_hits += 1

    # Feature requests without strong complaints or praise lean neutral
    req_hits = sum(1 for t in tokens if t in REQUEST_WORDS)

    score = 0.0
    if pos_hits + neg_hits > 0:
        score = (pos_hits - neg_hits) / (pos_hits + neg_hits + 1.0)

    if rating is not None:
        if rating <= 2:
            score = min(score, -0.35) if score < 0.2 else score - 0.3
        elif rating >= 4 and neg_hits == 0:
            score = max(score, 0.45)

    # Pure polite feature request with rating 3 or no negative words
    if neg_hits == 0 and pos_hits <= 1 and req_hits >= 1 and (rating is None or rating == 3):
        return {"sentiment": "neutral", "score": round(score, 3)}

    if score >= 0.2:
        label = "positive"
    elif score <= -0.15:
        label = "negative"
    else:
        label = "neutral"

    return {"sentiment": label, "score": round(score, 3)}
