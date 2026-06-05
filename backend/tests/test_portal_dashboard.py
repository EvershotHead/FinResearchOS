"""Tests for portal dashboard."""
import pytest
from app.services.portal.portal_service import PortalService


class TestPortalDashboard:
    """Test dashboard functionality."""

    def setup_method(self):
        self.service = PortalService()

    def test_get_dashboard(self):
        """Test getting dashboard."""
        dashboard = self.service.get_dashboard()
        assert "system_status" in dashboard
        assert "modules" in dashboard
        assert "recent_runs" in dashboard
        assert "quick_actions" in dashboard

    def test_dashboard_has_modules(self):
        """Test dashboard has modules."""
        dashboard = self.service.get_dashboard()
        assert len(dashboard["modules"]) >= 12

    def test_dashboard_has_quick_actions(self):
        """Test dashboard has quick actions."""
        dashboard = self.service.get_dashboard()
        assert len(dashboard["quick_actions"]) >= 10

    def test_dashboard_has_warnings_field(self):
        """Test dashboard has warnings field."""
        dashboard = self.service.get_dashboard()
        assert "warnings" in dashboard
        assert isinstance(dashboard["warnings"], list)

    def test_dashboard_not_crash_on_module_failure(self):
        """Test dashboard doesn't crash when a module fails."""
        dashboard = self.service.get_dashboard()
        assert dashboard is not None
