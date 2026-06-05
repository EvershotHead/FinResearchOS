"""Tests for global runs."""
import pytest
from app.services.portal.portal_service import PortalService


class TestGlobalRuns:
    """Test runs functionality."""

    def setup_method(self):
        self.service = PortalService()

    def test_list_runs(self):
        """Test listing runs."""
        runs = self.service.list_runs()
        assert isinstance(runs, list)

    def test_list_runs_with_filter(self):
        """Test listing runs with module filter."""
        runs = self.service.list_runs({"module": "backtestlab"})
        assert all(r["module"] == "backtestlab" for r in runs)

    def test_get_run_detail_nonexistent(self):
        """Test getting nonexistent run."""
        result = self.service.get_run_detail("nonexistent_run")
        assert result is None

    def test_get_recent_runs(self):
        """Test getting recent runs."""
        runs = self.service._get_recent_runs()
        assert isinstance(runs, list)
