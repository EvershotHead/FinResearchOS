"""RAG Retriever - orchestrates document loading, embedding, and retrieval."""
import os
from typing import Any

from .document_loader import DocumentLoader, DocumentChunk
from .embedding_provider import SimpleEmbeddingProvider, KeywordMatcher
from .vector_store import VectorStore

DOCS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "..", "docs")


class RAGRetriever:
    """Retriever for RAG system."""

    def __init__(self):
        self.document_loader = DocumentLoader()
        self.embedding_provider = SimpleEmbeddingProvider()
        self.keyword_matcher = KeywordMatcher()
        self.vector_store = VectorStore()
        self._indexed = False
        self._documents: list[dict] = []

    def index_docs(self, docs_dir: str = None) -> dict:
        """Index documentation files.

        Args:
            docs_dir: Directory containing documentation files.

        Returns:
            Indexing statistics.
        """
        if docs_dir is None:
            docs_dir = DOCS_DIR

        docs_dir = os.path.abspath(docs_dir)

        # Files to index
        doc_files = [
            "model_methodology.md",
            "architecture.md",
            "data_dictionary.md",
            "development_roadmap.md",
        ]

        # Add new docs if they exist
        for extra in ["ai_copilot.md", "ai_safety.md", "tool_calling.md"]:
            if os.path.exists(os.path.join(docs_dir, extra)):
                doc_files.append(extra)

        all_chunks = []
        for filename in doc_files:
            filepath = os.path.join(docs_dir, filename)
            if os.path.exists(filepath):
                try:
                    chunks = self.document_loader.load_file(filepath)
                    all_chunks.extend(chunks)
                except Exception as e:
                    print(f"Warning: Failed to load {filename}: {e}")

        # Index README
        readme_path = os.path.join(docs_dir, "..", "README.md")
        if os.path.exists(readme_path):
            try:
                chunks = self.document_loader.load_file(readme_path)
                all_chunks.extend(chunks)
            except Exception:
                pass

        # Store documents and build embeddings
        self._documents = [chunk.to_dict() for chunk in all_chunks]

        # Fit embedding model
        texts = [chunk.content for chunk in all_chunks]
        if texts:
            self.embedding_provider.fit(texts)

            # Generate embeddings and store
            self.vector_store.clear()
            for chunk in all_chunks:
                vector = self.embedding_provider.embed(chunk.content)
                self.vector_store.add(chunk.to_dict(), vector)

            self.vector_store.save()

        self._indexed = True

        return {
            "status": "success",
            "n_documents": len(set(c.document_id for c in all_chunks)),
            "n_chunks": len(all_chunks),
        }

    def load_index(self) -> bool:
        """Load existing index from disk."""
        if self.vector_store.load():
            self._documents = self.vector_store.documents
            self._indexed = True
            return True
        return False

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """Search for relevant documents.

        Args:
            query: Search query.
            top_k: Number of results to return.

        Returns:
            List of matching documents with scores.
        """
        # Try vector search first
        if self._indexed and self.vector_store.size() > 0:
            query_vector = self.embedding_provider.embed(query)
            results = self.vector_store.search(query_vector, top_k)

            # If we got good results, return them
            if results and results[0].get("score", 0) > 0.1:
                return results

        # Fallback to keyword search
        if self._documents:
            return self.keyword_matcher.match(query, self._documents, top_k)

        return []

    def add_document(self, filepath: str) -> dict:
        """Add a document to the index.

        Args:
            filepath: Path to the document.

        Returns:
            Document indexing result.
        """
        chunks = self.document_loader.load_file(filepath)

        for chunk in chunks:
            doc_dict = chunk.to_dict()
            self._documents.append(doc_dict)
            vector = self.embedding_provider.embed(chunk.content)
            self.vector_store.add(doc_dict, vector)

        self.vector_store.save()

        return {
            "document_id": chunks[0].document_id if chunks else "",
            "filename": os.path.basename(filepath),
            "n_chunks": len(chunks),
        }

    def get_stats(self) -> dict:
        """Get retriever statistics."""
        return {
            "indexed": self._indexed,
            "n_documents": len(set(d.get("document_id") for d in self._documents)),
            "n_chunks": len(self._documents),
        }
