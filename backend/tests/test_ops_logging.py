"""Tests for operations logging."""
import pytest
from app.services.ops.ops_service import OpsService, mask_secret


class TestOpsLogging:
    """Test logging functionality."""

    def setup_method(self):
        self.service = OpsService()

    def test_write_log(self):
        """Test writing a log entry."""
        self.service.write_log("INFO", "Test message", module="test")
        logs = self.service.query_logs(limit=10)
        assert logs["total"] >= 1

    def test_write_log_with_request_id(self):
        """Test writing log with request_id."""
        self.service.write_log("INFO", "Request log", request_id="req_test_001")
        logs = self.service.query_logs(request_id="req_test_001")
        assert logs["total"] >= 1

    def test_query_logs_by_level(self):
        """Test querying logs by level."""
        self.service.write_log("INFO", "Info message")
        self.service.write_log("ERROR", "Error message")
        error_logs = self.service.query_logs(level="ERROR")
        assert all(l["level"] == "ERROR" for l in error_logs["logs"])

    def test_query_logs_by_module(self):
        """Test querying logs by module."""
        self.service.write_log("INFO", "Module log", module="test_module")
        logs = self.service.query_logs(module="test_module")
        assert logs["total"] >= 1

    def test_query_logs_by_keyword(self):
        """Test querying logs by keyword."""
        self.service.write_log("INFO", "UniqueKeyword test")
        logs = self.service.query_logs(query="UniqueKeyword")
        assert logs["total"] >= 1

    def test_record_error(self):
        """Test recording an error."""
        self.service.record_error("TEST_ERROR", "Test error message", module="test")
        errors = self.service.query_errors()
        assert errors["total"] >= 1

    def test_record_error_with_request_id(self):
        """Test recording error with request_id."""
        self.service.record_error("TEST_ERROR", "Request error", request_id="req_err_001")
        errors = self.service.query_errors()
        assert any(e.get("request_id") == "req_err_001" for e in errors["errors"])

    def test_get_error_by_id(self):
        """Test getting error by ID."""
        self.service.record_error("TEST_ERROR", "Get error test")
        errors = self.service.query_errors(limit=1)
        if errors["errors"]:
            error_id = errors["errors"][0]["error_id"]
            loaded = self.service.get_error(error_id)
            assert loaded is not None

    def test_mask_secret(self):
        """Test secret masking."""
        assert mask_secret(None) == "not configured"
        assert mask_secret("") == "not configured"
        assert mask_secret("abc") == "****"
        assert mask_secret("abcdefgh") == "ab****gh"
        assert mask_secret("abcdefghijklmnop") == "abcd****mnop"

    def test_mask_dict_secrets(self):
        """Test masking secrets in dict."""
        d = {"api_key": "secret123456", "name": "test"}
        masked = self.service._mask_dict_secrets(d)
        assert masked["api_key"] != "secret123456"
        assert masked["name"] == "test"
