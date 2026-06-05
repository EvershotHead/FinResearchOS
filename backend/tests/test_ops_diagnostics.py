"""Tests for operations diagnostics."""
import pytest
from app.services.ops.ops_service import OpsService


class TestOpsDiagnostics:
    """Test diagnostics functionality."""

    def setup_method(self):
        self.service = OpsService()

    def test_generate_diagnostics(self):
        """Test generating diagnostics report."""
        result = self.service.generate_diagnostics()
        assert result["status"] == "success"
        assert "content_markdown" in result
        assert len(result["content_markdown"]) > 0

    def test_diagnostics_includes_health(self):
        """Test diagnostics includes health summary."""
        result = self.service.generate_diagnostics()
        assert "health_status" in result.get("summary", {})

    def test_diagnostics_includes_config(self):
        """Test diagnostics includes config summary."""
        result = self.service.generate_diagnostics({"include_config": True})
        assert "环境" in result["content_markdown"]

    def test_diagnostics_includes_metrics(self):
        """Test diagnostics includes metrics."""
        result = self.service.generate_diagnostics({"include_metrics": True})
        assert "API" in result["content_markdown"]

    def test_diagnostics_redacts_secrets(self):
        """Test diagnostics redacts secrets."""
        result = self.service.generate_diagnostics({"redact_secrets": True})
        # Should not contain raw env values
        content = result["content_markdown"]
        assert "****" in content or "not configured" in content

    def test_diagnostics_has_file_path(self):
        """Test diagnostics has file path."""
        result = self.service.generate_diagnostics()
        assert result.get("file_path") is not None

    def test_diagnostics_empty_logs(self):
        """Test diagnostics works with empty logs."""
        result = self.service.generate_diagnostics({"include_logs": True})
        assert result["status"] == "success"
