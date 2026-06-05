"""Tests for operations audit."""
import pytest
from app.services.ops.ops_service import OpsService


class TestOpsAudit:
    """Test audit functionality."""

    def setup_method(self):
        self.service = OpsService()

    def test_record_audit(self):
        """Test recording an audit event."""
        self.service.record_audit("test_action", "test_resource", module="test")
        events = self.service.query_audit()
        assert events["total"] >= 1

    def test_query_audit_by_module(self):
        """Test querying audit by module."""
        self.service.record_audit("action1", "resource1", module="module_a")
        self.service.record_audit("action2", "resource2", module="module_b")
        events = self.service.query_audit(module="module_a")
        assert all(e.get("module") == "module_a" for e in events["events"])

    def test_query_audit_by_action(self):
        """Test querying audit by action."""
        self.service.record_audit("unique_action", "resource")
        events = self.service.query_audit(action="unique_action")
        assert events["total"] >= 1

    def test_query_audit_by_outcome(self):
        """Test querying audit by outcome."""
        self.service.record_audit("action", "resource", outcome="success")
        self.service.record_audit("action", "resource", outcome="failure")
        success_events = self.service.query_audit(outcome="success")
        assert all(e.get("outcome") == "success" for e in success_events["events"])

    def test_audit_masks_secrets(self):
        """Test that audit masks secrets in metadata."""
        self.service.record_audit("action", "resource", metadata={"api_key": "secret123456"})
        events = self.service.query_audit(limit=1)
        if events["events"]:
            meta = events["events"][0].get("metadata", {})
            assert meta.get("api_key") != "secret123456"
