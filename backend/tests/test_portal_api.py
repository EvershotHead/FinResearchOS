"""Tests for portal API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestPortalDashboard:
    """Test dashboard endpoint."""

    def test_get_dashboard(self):
        """Test getting dashboard."""
        response = client.get("/api/v1/portal/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert "modules" in data
        assert "quick_actions" in data


class TestPortalModules:
    """Test modules endpoints."""

    def test_list_modules(self):
        """Test listing modules."""
        response = client.get("/api/v1/portal/modules")
        assert response.status_code == 200
        data = response.json()
        assert "modules" in data
        assert len(data["modules"]) >= 12

    def test_get_module(self):
        """Test getting a module."""
        response = client.get("/api/v1/portal/modules/backtestlab")
        assert response.status_code == 200
        assert response.json()["module_id"] == "backtestlab"

    def test_get_module_not_found(self):
        """Test getting nonexistent module."""
        response = client.get("/api/v1/portal/modules/nonexistent")
        assert response.status_code == 404


class TestPortalNavigation:
    """Test navigation endpoint."""

    def test_get_navigation(self):
        """Test getting navigation."""
        response = client.get("/api/v1/portal/navigation")
        assert response.status_code == 200
        data = response.json()
        assert "groups" in data


class TestPortalSearch:
    """Test search endpoint."""

    def test_search(self):
        """Test searching."""
        response = client.get("/api/v1/portal/search?q=backtest")
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "query" in data

    def test_search_empty(self):
        """Test empty search."""
        response = client.get("/api/v1/portal/search?q=")
        assert response.status_code == 200


class TestPortalActivity:
    """Test activity endpoint."""

    def test_get_activity(self):
        """Test getting activity."""
        response = client.get("/api/v1/portal/activity")
        assert response.status_code == 200
        assert "activities" in response.json()


class TestPortalRuns:
    """Test runs endpoint."""

    def test_list_runs(self):
        """Test listing runs."""
        response = client.get("/api/v1/portal/runs")
        assert response.status_code == 200
        assert "runs" in response.json()


class TestPortalReports:
    """Test reports endpoint."""

    def test_list_reports(self):
        """Test listing reports."""
        response = client.get("/api/v1/portal/reports")
        assert response.status_code == 200
        assert "reports" in response.json()


class TestPortalNotifications:
    """Test notifications endpoint."""

    def test_list_notifications(self):
        """Test listing notifications."""
        response = client.get("/api/v1/portal/notifications")
        assert response.status_code == 200
        assert "notifications" in response.json()


class TestPortalSettings:
    """Test settings endpoints."""

    def test_get_settings(self):
        """Test getting settings."""
        response = client.get("/api/v1/portal/settings")
        assert response.status_code == 200
        assert "theme" in response.json()

    def test_update_settings(self):
        """Test updating settings."""
        response = client.patch("/api/v1/portal/settings", json={"theme": "dark"})
        assert response.status_code == 200


class TestPortalDemo:
    """Test demo endpoints."""

    def test_get_demo_status(self):
        """Test getting demo status."""
        response = client.get("/api/v1/portal/demo/status")
        assert response.status_code == 200
        assert "demo_ready" in response.json()


class TestPortalHelp:
    """Test help endpoints."""

    def test_list_help_docs(self):
        """Test listing help docs."""
        response = client.get("/api/v1/portal/help")
        assert response.status_code == 200
        data = response.json()
        assert "docs" in data
        assert len(data["docs"]) >= 10


class TestPortalSystem:
    """Test system endpoints."""

    def test_system_overview(self):
        """Test system overview."""
        response = client.get("/api/v1/portal/system-overview")
        assert response.status_code == 200
        assert "modules" in response.json()

    def test_research_flow(self):
        """Test research flow."""
        response = client.get("/api/v1/portal/research-flow")
        assert response.status_code == 200
        assert "flow" in response.json()
