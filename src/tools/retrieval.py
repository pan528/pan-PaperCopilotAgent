from __future__ import annotations

import math
import re
from collections import Counter

from src.schemas.state import EvidenceSnippet, SourceDocument
from src.utils.io import short_text

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except Exception:
    TfidfVectorizer = None
    cosine_similarity = None


class SimpleRetriever:
    """Use TF-IDF when available, otherwise fall back to keyword overlap."""

    def __init__(self, documents: list[SourceDocument]) -> None:
        self.documents = documents
        self.vectorizer = None
        self.matrix = None
        if documents and TfidfVectorizer is not None and cosine_similarity is not None:
            self.vectorizer = TfidfVectorizer(stop_words=None)
            self.matrix = self.vectorizer.fit_transform(doc.content for doc in documents)

    def query(self, query_text: str, top_k: int = 5) -> list[EvidenceSnippet]:
        if not self.documents:
            return []
        if self.vectorizer is not None and self.matrix is not None:
            query_vec = self.vectorizer.transform([query_text])
            scores = cosine_similarity(query_vec, self.matrix).ravel()
            ranked = sorted(enumerate(scores), key=lambda item: float(item[1]), reverse=True)
            return [
                self._to_snippet(self.documents[index], float(score))
                for index, score in ranked[:top_k]
            ]
        return self._keyword_query(query_text, top_k=top_k)

    def _keyword_query(self, query_text: str, top_k: int) -> list[EvidenceSnippet]:
        query_counter = Counter(_tokenize(query_text))
        scored: list[tuple[SourceDocument, float]] = []
        for doc in self.documents:
            doc_counter = Counter(_tokenize(doc.content))
            overlap = sum(min(query_counter[token], doc_counter[token]) for token in query_counter)
            score = overlap / math.sqrt(max(sum(doc_counter.values()), 1))
            scored.append((doc, score))
        ranked = sorted(scored, key=lambda item: item[1], reverse=True)
        return [self._to_snippet(doc, score) for doc, score in ranked[:top_k]]

    @staticmethod
    def _to_snippet(doc: SourceDocument, score: float) -> EvidenceSnippet:
        return EvidenceSnippet(
            source_id=doc.source_id,
            title=doc.title,
            snippet=short_text(doc.content, 220),
            score=score,
            path=doc.path,
        )


def _tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())
