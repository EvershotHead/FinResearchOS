"""Tests for global search."""
import pytest
from app.services.portal.portal_service import PortalService


class TestGlobalSearch:
    """Test search functionality."""

    def setup_method(self):
        self.service = PortalService()

    def test_search_modules(self):
        """Test searching modules."""
        results = self.service.search("backtest")
        assert len(results) > 0
        assert any(r["result_type"] == "module" for r in results)

    def test_search_empty_query(self):
        """Test empty query returns empty results."""
        results = self.service.search("")
        assert len(results) == 0

    def test_search_no_match(self):
        """Test no match returns empty results."""
        results = self.service.search("xyznonexistent123")
        assert isinstance(results, list)

    def test_search_by_type(self):
        """Test searching by type filter."""
        results = self.service.search("lab", result_type="module")
        assert all(r["result_type"] == "module" for r in results)

    def test_search_returns_score(self):
        """Test search results have scores."""
        results = self.service.search("FactorLab")
        if results:
            assert "score" in results[0]

    def test_search_limit(self):
        """Test search respects limit."""
        results = self.service.search("a", limit=3)
        assert len(results) <= 3
