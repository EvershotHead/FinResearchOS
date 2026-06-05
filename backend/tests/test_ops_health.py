"""Tests for operations health check."""
import pytest
from app.services.ops.ops_service import OpsService


class TestOpsHealth:
    """Test health check functionality."""

    def setup_method(self):
        self.service = OpsService()

    def test_check_health(self):
        """Test comprehensive health check."""
        health = self.service.check_health()
        assert "status" in health
        assert health["status"] in ("healthy", "degraded", "unhealthy")
        assert "services" in health
        assert len(health["services"]) > 0

    def test_check_liveness(self):
        """Test liveness check."""
        result = self.service.check_liveness()
        assert result["status"] == "ok"

    def test_check_readiness(self):
        """Test readiness check."""
        result = self.service.check_readiness()
        assert "ready" in result
        assert "status" in result

    def test_health_includes_backend(self):
        """Test health includes backend service."""
        health = self.service.check_health()
        services = [s["service_name"] for s in health["services"]]
        assert "backend" in services

    def test_health_includes_duckdb(self):
        """Test health includes duckdb service."""
        health = self.service.check_health()
        services = [s["service_name"] for s in health["services"]]
        assert "duckdb" in services

    def test_health_includes_scheduler(self):
        """Test health includes scheduler service."""
        health = self.service.check_health()
        services = [s["service_name"] for s in health["services"]]
        assert "scheduler" in services

    def test_health_has_version(self):
        """Test health has version."""
        health = self.service.check_health()
        assert health.get("version") is not None

    def test_health_has_uptime(self):
        """Test health has uptime."""
        health = self.service.check_health()
        assert health.get("uptime_seconds") is not None
