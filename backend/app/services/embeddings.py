"""Offline-first dense semantic embedding and hybrid similarity engine."""

import hashlib
import math
import re
from typing import Iterable, List, Sequence

EMBEDDING_DIM = 128
_TOKEN_RE = re.compile(r"[a-z0-9_]+")
_STOPWORDS = {
    "the", "a", "an", "and", "or", "is", "are", "was", "were", "to", "of",
    "in", "on", "for", "with", "at", "by", "from", "this", "that", "it",
    "be", "as", "my", "your", "me", "i", "you", "we", "they", "what", "how",
}


def tokenize(text: str) -> List[str]:
    tokens = _TOKEN_RE.findall(text.lower())
    filtered = [t for t in tokens if len(t) > 1 and t not in _STOPWORDS]
    return filtered if filtered else tokens


def _accumulate_feature(vec: List[float], feature: str, weight: float) -> None:
    digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
    bucket = int.from_bytes(digest[:4], "little") % EMBEDDING_DIM
    sign = 1.0 if (digest[4] & 1) == 0 else -1.0
    vec[bucket] += sign * weight


def embed_text(text: str) -> List[float]:
    """Generate a normalized 128-dim dense vector using word, bigram, and char-trigram hashing."""
    vec = [0.0] * EMBEDDING_DIM
    tokens = tokenize(text)
    if not tokens:
        return vec

    for idx, tok in enumerate(tokens):
        _accumulate_feature(vec, f"w:{tok}", 2.0)
        if idx + 1 < len(tokens):
            _accumulate_feature(vec, f"b:{tok}_{tokens[idx + 1]}", 1.4)
        padded = f"^{tok}$"
        for i in range(max(0, len(padded) - 2)):
            _accumulate_feature(vec, f"c:{padded[i:i + 3]}", 0.45)

    norm = math.sqrt(sum(v * v for v in vec))
    if norm == 0.0:
        return vec
    return [round(v / norm, 6) for v in vec]


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb)))


def lexical_overlap_score(query_tokens: Iterable[str], candidate_text: str) -> float:
    qset = set(query_tokens)
    if not qset:
        return 0.0
    cset = set(tokenize(candidate_text))
    if not cset:
        return 0.0
    return len(qset & cset) / len(qset)
