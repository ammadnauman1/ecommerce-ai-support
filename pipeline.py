"""Knowledge pipeline: chunking -> embeddings -> semantic retrieval."""
import re
from typing import Callable, Optional

import numpy as np


def chunk_text(text: str, max_words: int = 45, overlap: int = 8) -> list[str]:
    """Split a document into small overlapping pieces, on sentence boundaries."""
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
    chunks, cur = [], []
    for s in sentences:
        words = s.split()
        if cur and len(cur) + len(words) > max_words:
            chunks.append(" ".join(cur))
            cur = cur[-overlap:]
        cur += words
    if cur:
        chunks.append(" ".join(cur))
    return chunks


class Index:
    def __init__(self):
        self.chunks: list[dict] = []
        self.method = "not built"
        self.dim = 0
        self._vecs: Optional[np.ndarray] = None
        self._tfidf = None
        self._mat = None
        self._embed: Optional[Callable] = None

    def build(self, docs: list[dict], embed_fn: Optional[Callable] = None) -> None:
        from sklearn.feature_extraction.text import TfidfVectorizer

        chunks = []
        for d in docs:
            for i, t in enumerate(chunk_text(d["content"])):
                chunks.append({"chunk_id": f'{d["id"]}-{i + 1}', "id": d["id"], "title": d["title"],
                               "intent_category": d.get("intent_category"), "content": t})
        self.chunks = chunks
        texts = [f'{c["title"]}. {c["content"]}' for c in chunks]
        self._embed, self._vecs = embed_fn, None
        # keyword (TF-IDF) index is always built: it is the safety net
        self._tfidf = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self._mat = self._tfidf.fit_transform(texts) if texts else None
        self.method, self.dim = "tfidf (keyword vectors)", (len(self._tfidf.vocabulary_) if texts else 0)
        if embed_fn and texts:
            try:
                v = np.array(embed_fn(texts), dtype=float)
                v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
                self._vecs = v
                self.method, self.dim = "gemini-embedding (semantic vectors)", int(v.shape[1])
            except Exception:
                self._vecs = None

    def search(self, query: str, k: int = 3, intent: Optional[str] = None) -> list[dict]:
        if not self.chunks:
            return []
        scores = None
        if self._vecs is not None and self._embed is not None:
            try:
                q = np.array(self._embed([query])[0], dtype=float)
                q /= np.linalg.norm(q) + 1e-9
                scores = self._vecs @ q
            except Exception:
                scores = None
        if scores is None:
            qv = self._tfidf.transform([query])
            scores = (self._mat @ qv.T).toarray().ravel()
        scores = np.array(scores, dtype=float)
        for i, c in enumerate(self.chunks):  # small boost if the intent model agrees
            if intent and c.get("intent_category") == intent:
                scores[i] += 0.05
        top = np.argsort(-scores)[:k]
        return [{**self.chunks[i], "similarity": round(float(scores[i]), 4)} for i in top]


def parse_products(text: str) -> list[dict]:
    """Lines like:  Wireless Earbuds, 4500   (or 'Name - 4500')"""
    out = []
    for line in text.splitlines():
        m = re.match(r"^\s*(.+?)\s*[,\-|:]\s*(?:PKR|Rs\.?)?\s*([\d.]+)\s*$", line)
        if m:
            out.append({"name": m.group(1).strip(), "price": float(m.group(2))})
    return out
