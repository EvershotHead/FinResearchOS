"""Vector store for RAG system - local JSON + numpy similarity."""
import json
import os
from typing import Any


class VectorStore:
    """Simple vector store using JSON persistence."""

    def __init__(self, store_path: str = None):
        if store_path is None:
            store_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
                "data", "copilot", "vector_store.json"
            )
        self.store_path = store_path
        self.documents: list[dict] = []
        self.vectors: list[list[float]] = []
        self._ensure_dir()

    def _ensure_dir(self):
        """Ensure the store directory exists."""
        os.makedirs(os.path.dirname(self.store_path), exist_ok=True)

    def add(self, document: dict, vector: list[float]) -> None:
        """Add a document with its vector.

        Args:
            document: Document dict.
            vector: Embedding vector.
        """
        self.documents.append(document)
        self.vectors.append(vector)

    def search(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        """Search for similar documents.

        Args:
            query_vector: Query embedding vector.
            top_k: Number of results to return.

        Returns:
            List of matching documents with scores.
        """
        if not self.vectors:
            return []

        import math

        scores = []
        for i, doc_vector in enumerate(self.vectors):
            # Cosine similarity
            dot = sum(a * b for a, b in zip(query_vector, doc_vector))
            norm1 = math.sqrt(sum(a * a for a in query_vector))
            norm2 = math.sqrt(sum(b * b for b in doc_vector))

            if norm1 == 0 or norm2 == 0:
                score = 0.0
            else:
                score = dot / (norm1 * norm2)

            scores.append((score, i))

        # Sort by score descending
        scores.sort(reverse=True)

        results = []
        for score, idx in scores[:top_k]:
            doc = self.documents[idx].copy()
            doc["score"] = round(score, 4)
            results.append(doc)

        return results

    def save(self) -> None:
        """Save store to disk."""
        data = {
            "documents": self.documents,
            "vectors": self.vectors,
        }
        with open(self.store_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

    def load(self) -> bool:
        """Load store from disk. Returns True if successful."""
        if not os.path.exists(self.store_path):
            return False

        try:
            with open(self.store_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.documents = data.get("documents", [])
            self.vectors = data.get("vectors", [])
            return True
        except Exception:
            return False

    def clear(self) -> None:
        """Clear the store."""
        self.documents = []
        self.vectors = []

    def size(self) -> int:
        """Get number of documents in store."""
        return len(self.documents)
