"""Tests for operations API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestOpsHealth:
    """Test health API endpoints."""

    def test_health(self):
        """Test health endpoint."""
        response = client.get("/api/v1/ops/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "services" in data

    def test_liveness(self):
        """Test liveness endpoint."""
        response = client.get("/api/v1/ops/liveness")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_readiness(self):
        """Test readiness endpoint."""
        response = client.get("/api/v1/ops/readiness")
        assert response.status_code == 200
        assert "ready" in response.json()


class TestOpsMetrics:
    """Test metrics API endpoints."""

    def test_metrics_summary(self):
        """Test metrics summary endpoint."""
        response = client.get("/api/v1/ops/metrics/summary")
        assert response.status_code == 200
        data = response.json()
        assert "api" in data
        assert "automation" in data

    def test_metrics_prometheus(self):
        """Test prometheus metrics endpoint."""
        response = client.get("/api/v1/ops/metrics/prometheus")
        assert response.status_code == 200


class TestOpsLogs:
    """Test log API endpoints."""

    def test_query_logs(self):
        """Test log query endpoint."""
        response = client.get("/api/v1/ops/logs")
        assert response.status_code == 200
        assert "logs" in response.json()

    def test_query_errors(self):
        """Test error query endpoint."""
        response = client.get("/api/v1/ops/errors")
        assert response.status_code == 200
        assert "errors" in response.json()


class TestOpsAudit:
    """Test audit API endpoints."""

    def test_query_audit(self):
        """Test audit query endpoint."""
        response = client.get("/api/v1/ops/audit")
        assert response.status_code == 200
        assert "events" in response.json()


class TestOpsConfig:
    """Test config API endpoints."""

    def test_config_status(self):
        """Test config status endpoint."""
        response = client.get("/api/v1/ops/config/status")
        assert response.status_code == 200
        data = response.json()
        assert "environment" in data
        assert "required" in data

    def test_config_snapshot(self):
        """Test config snapshot endpoint."""
        response = client.get("/api/v1/ops/config/snapshot")
        assert response.status_code == 200
        assert "snapshot_id" in response.json()


class TestOpsBackups:
    """Test backup API endpoints."""

    def test_create_backup(self):
        """Test create backup endpoint."""
        response = client.post("/api/v1/ops/backups")
        assert response.status_code == 200
        assert response.json()["status"] == "success"

    def test_list_backups(self):
        """Test list backups endpoint."""
        response = client.get("/api/v1/ops/backups")
        assert response.status_code == 200
        assert "backups" in response.json()


class TestOpsDiagnostics:
    """Test diagnostics API endpoints."""

    def test_generate_diagnostics(self):
        """Test generate diagnostics endpoint."""
        response = client.post("/api/v1/ops/diagnostics")
        assert response.status_code == 200
        assert response.json()["status"] == "success"


class TestOpsSystemInfo:
    """Test system info API endpoints."""

    def test_system_info(self):
        """Test system info endpoint."""
        response = client.get("/api/v1/ops/system/info")
        assert response.status_code == 200
        assert "platform" in response.json()


class TestGovernance:
    """Test governance API endpoints."""

    def test_list_users(self):
        """Test list users endpoint."""
        response = client.get("/api/v1/governance/users")
        assert response.status_code == 200
        assert "users" in response.json()

    def test_check_permission(self):
        """Test check permission endpoint."""
        response = client.get("/api/v1/governance/permissions/check?action=read&resource_type=system")
        assert response.status_code == 200
        assert "allowed" in response.json()

    def test_list_api_keys(self):
        """Test list API keys endpoint."""
        response = client.get("/api/v1/governance/api-keys")
        assert response.status_code == 200
        assert "keys" in response.json()


class TestSecurityHeaders:
    """Test security headers."""

    def test_security_headers(self):
        """Test that security headers are present."""
        response = client.get("/api/v1/ops/liveness")
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        assert response.headers.get("X-Frame-Options") == "DENY"

    def test_request_id_header(self):
        """Test that request_id header is present."""
        response = client.get("/api/v1/ops/liveness")
        assert response.headers.get("X-Request-ID") is not None
