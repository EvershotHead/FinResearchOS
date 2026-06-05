"""Tests for AI RAG system."""
import os
import tempfile
import pytest
from app.services.ai.rag.document_loader import DocumentLoader, DocumentChunk
from app.services.ai.rag.text_splitter import TextSplitter
from app.services.ai.rag.embedding_provider import SimpleEmbeddingProvider, KeywordMatcher
from app.services.ai.rag.vector_store import VectorStore
from app.services.ai.rag.retriever import RAGRetriever


class TestDocumentLoader:
    """Test DocumentLoader functionality."""

    def setup_method(self):
        self.loader = DocumentLoader(chunk_size=200, chunk_overlap=50)

    def test_load_markdown(self):
        """Test loading markdown file."""
        # Create temp markdown file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write("# Test\n\nThis is a test document.\n\n## Section 1\n\nContent here.")
            filepath = f.name

        try:
            chunks = self.loader.load_markdown(filepath)
            assert len(chunks) > 0
            assert chunks[0].metadata.get("file_type") == "markdown"
        finally:
            os.unlink(filepath)

    def test_load_text(self):
        """Test loading text file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("This is a test text file with some content.")
            filepath = f.name

        try:
            chunks = self.loader.load_text(filepath)
            assert len(chunks) > 0
            assert chunks[0].metadata.get("file_type") == "text"
        finally:
            os.unlink(filepath)

    def test_load_csv(self):
        """Test loading CSV file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("name,value\ntest1,100\ntest2,200")
            filepath = f.name

        try:
            chunks = self.loader.load_csv_summary(filepath)
            assert len(chunks) > 0
            assert chunks[0].metadata.get("file_type") == "csv"
        finally:
            os.unlink(filepath)


class TestTextSplitter:
    """Test TextSplitter functionality."""

    def setup_method(self):
        self.splitter = TextSplitter(chunk_size=100, chunk_overlap=20)

    def test_short_text(self):
        """Test splitting short text."""
        text = "Short text"
        chunks = self.splitter.split(text)
        assert len(chunks) == 1
        assert chunks[0] == text

    def test_long_text(self):
        """Test splitting long text."""
        text = "A" * 300
        chunks = self.splitter.split(text)
        assert len(chunks) > 1

    def test_empty_text(self):
        """Test splitting empty text."""
        chunks = self.splitter.split("")
        assert len(chunks) == 0


class TestSimpleEmbeddingProvider:
    """Test SimpleEmbeddingProvider functionality."""

    def setup_method(self):
        self.provider = SimpleEmbeddingProvider()

    def test_fit_and_embed(self):
        """Test fitting and embedding."""
        docs = ["this is a test", "another test document", "machine learning"]
        self.provider.fit(docs)
        vector = self.provider.embed("test")
        assert len(vector) > 0

    def test_similarity(self):
        """Test similarity calculation."""
        self.provider.fit(["hello world", "test document"])
        vec1 = self.provider.embed("hello")
        vec2 = self.provider.embed("hello")
        sim = self.provider.similarity(vec1, vec2)
        assert sim > 0.9  # Same content should be very similar


class TestKeywordMatcher:
    """Test KeywordMatcher functionality."""

    def setup_method(self):
        self.matcher = KeywordMatcher()

    def test_match(self):
        """Test keyword matching."""
        docs = [
            {"content": "Sharpe Ratio is a risk metric", "source": "test.md"},
            {"content": "Portfolio optimization", "source": "test2.md"},
        ]
        results = self.matcher.match("Sharpe", docs, top_k=2)
        assert len(results) > 0
        assert results[0].get("score", 0) > 0


class TestVectorStore:
    """Test VectorStore functionality."""

    def setup_method(self):
        self.store = VectorStore(store_path="/tmp/test_vector_store.json")

    def test_add_and_search(self):
        """Test adding and searching vectors."""
        self.store.add({"content": "test"}, [1.0, 0.0, 0.0])
        self.store.add({"content": "other"}, [0.0, 1.0, 0.0])

        results = self.store.search([1.0, 0.0, 0.0], top_k=1)
        assert len(results) == 1
        assert results[0]["content"] == "test"

    def test_save_and_load(self):
        """Test saving and loading store."""
        self.store.add({"content": "test"}, [1.0, 0.0])
        self.store.save()

        new_store = VectorStore(store_path="/tmp/test_vector_store.json")
        assert new_store.load() is True
        assert new_store.size() == 1

    def test_clear(self):
        """Test clearing store."""
        self.store.add({"content": "test"}, [1.0])
        self.store.clear()
        assert self.store.size() == 0


class TestRAGRetriever:
    """Test RAGRetriever functionality."""

    def setup_method(self):
        self.retriever = RAGRetriever()

    def test_search_without_index(self):
        """Test search without index returns empty."""
        results = self.retriever.search("test query")
        assert isinstance(results, list)
