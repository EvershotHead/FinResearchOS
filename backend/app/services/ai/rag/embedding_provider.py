"""Embedding provider for RAG system - simple keyword/TF-IDF fallback."""
import math
import re
from collections import Counter
from typing import Any


class SimpleEmbeddingProvider:
    """Simple TF-IDF based embedding provider that works without external dependencies."""

    def __init__(self):
        self.vocabulary: dict[str, int] = {}
        self.idf_scores: dict[str, float] = {}
        self._fitted = False

    def fit(self, documents: list[str]) -> None:
        """Fit the embedding model on a corpus of documents.

        Args:
            documents: List of document texts.
        """
        # Build vocabulary
        doc_freq = Counter()
        all_terms = set()

        for doc in documents:
            terms = self._tokenize(doc)
            unique_terms = set(terms)
            for term in unique_terms:
                doc_freq[term] += 1
            all_terms.update(terms)

        # Build vocabulary index
        self.vocabulary = {term: idx for idx, term in enumerate(sorted(all_terms))}

        # Calculate IDF scores
        n_docs = len(documents)
        self.idf_scores = {
            term: math.log((n_docs + 1) / (freq + 1)) + 1
            for term, freq in doc_freq.items()
        }

        self._fitted = True

    def embed(self, text: str) -> list[float]:
        """Generate embedding vector for text.

        Args:
            text: Text to embed.

        Returns:
            Embedding vector as list of floats.
        """
        terms = self._tokenize(text)
        term_counts = Counter(terms)

        # Create TF-IDF vector
        vector = [0.0] * len(self.vocabulary)

        for term, count in term_counts.items():
            if term in self.vocabulary:
                tf = count / len(terms) if terms else 0
                idf = self.idf_scores.get(term, 1.0)
                vector[self.vocabulary[term]] = tf * idf

        # Normalize
        norm = math.sqrt(sum(v * v for v in vector))
        if norm > 0:
            vector = [v / norm for v in vector]

        return vector

    def similarity(self, vec1: list[float], vec2: list[float]) -> float:
        """Calculate cosine similarity between two vectors.

        Args:
            vec1: First vector.
            vec2: Second vector.

        Returns:
            Cosine similarity score.
        """
        if len(vec1) != len(vec2):
            return 0.0

        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def _tokenize(self, text: str) -> list[str]:
        """Tokenize text into terms.

        Args:
            text: Text to tokenize.

        Returns:
            List of terms.
        """
        # Lowercase
        text = text.lower()

        # Split by non-alphanumeric (for English)
        terms = re.findall(r'[a-z0-9]+', text)

        # Also extract Chinese characters as individual tokens
        chinese_chars = re.findall(r'[一-鿿]', text)
        terms.extend(chinese_chars)

        # Filter short terms
        terms = [t for t in terms if len(t) > 1 or t in '一二三四五六七八九十百千万亿']

        return terms


class KeywordMatcher:
    """Simple keyword-based matcher for fallback when embeddings aren't available."""

    def match(self, query: str, documents: list[dict], top_k: int = 5) -> list[dict]:
        """Match query against documents using keyword overlap.

        Args:
            query: Search query.
            documents: List of document dicts with 'content' key.
            top_k: Number of results to return.

        Returns:
            List of matched documents with scores.
        """
        query_terms = set(self._tokenize(query))
        if not query_terms:
            return []

        results = []
        for doc in documents:
            content = doc.get("content", "")
            doc_terms = set(self._tokenize(content))

            # Calculate Jaccard-like similarity
            intersection = query_terms & doc_terms
            union = query_terms | doc_terms

            if not union:
                continue

            score = len(intersection) / len(union)

            # Boost for title/section matches
            section = doc.get("section", "").lower()
            for term in query_terms:
                if term in section:
                    score += 0.2

            if score > 0:
                results.append({**doc, "score": min(score, 1.0)})

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def _tokenize(self, text: str) -> list[str]:
        """Tokenize text."""
        text = text.lower()
        terms = re.findall(r'[a-z0-9]+', text)
        chinese_chars = re.findall(r'[一-鿿]', text)
        terms.extend(chinese_chars)
        return [t for t in terms if len(t) > 1]
