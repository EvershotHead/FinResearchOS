"""Tests for global reports."""
import pytest
from app.services.portal.portal_service import PortalService


class TestGlobalReports:
    """Test reports functionality."""

    def setup_method(self):
        self.service = PortalService()

    def test_list_reports(self):
        """Test listing reports."""
        reports = self.service.list_reports()
        assert isinstance(reports, list)

    def test_list_reports_with_filter(self):
        """Test listing reports with type filter."""
        reports = self.service.list_reports({"module": "workspace"})
        assert all(r.get("module") == "workspace" for r in reports)

    def test_get_report_detail_nonexistent(self):
        """Test getting nonexistent report."""
        result = self.service.get_report_detail("nonexistent")
        assert result is None
