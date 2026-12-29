"""Hybrid search where permissions are applied before ranking."""
import re
import numpy as np
from rank_bm25 import BM25Okapi


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def rrf(rankings, k=60):
    """Reciprocal rank fusion of several ranked lists of ids."""
    score = {}
    for ranking in rankings:
        for rank, i in enumerate(ranking):
            score[i] = score.get(i, 0) + 1 / (k + rank + 1)
    return sorted(score, key=score.get, reverse=True)


class Index:
    def __init__(self, pages, vectors=None):
        self.pages = pages
        self.bm25 = BM25Okapi([tokens(p["text"]) or ["empty"] for p in pages])
        self.vectors = vectors

    def search(self, query, allowed_companies, k=5, mode="hybrid", query_vector=None, depth=50):
        visible = np.array([i for i, p in enumerate(self.pages) if p["company"] in allowed_companies], dtype=int)
        if not len(visible):
            return []
        rankings = []
        if mode in ("bm25", "hybrid"):
            s = self.bm25.get_scores(tokens(query))[visible]
            rankings.append(visible[np.argsort(-s, kind="stable")][:depth].tolist())
        if mode in ("dense", "hybrid"):
            s = self.vectors[visible] @ query_vector
            rankings.append(visible[np.argsort(-s, kind="stable")][:depth].tolist())
        return rrf(rankings)[:k]
