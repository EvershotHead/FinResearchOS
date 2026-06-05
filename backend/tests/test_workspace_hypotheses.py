"""Tests for workspace hypothesis operations."""
import pytest
from app.services.workspace.workspace_service import WorkspaceService


class TestWorkspaceHypotheses:
    """Test hypothesis operations."""

    def setup_method(self):
        self.service = WorkspaceService()
        self.project = self.service.create_project({"title": "Test Project"})

    def test_create_hypothesis(self):
        """Test creating a hypothesis."""
        hyp = self.service.create_hypothesis(self.project["project_id"], {
            "statement": "Momentum factor has predictive power",
            "rationale": "Based on IC analysis",
        })
        assert hyp["statement"] == "Momentum factor has predictive power"
        assert hyp["status"] == "untested"

    def test_create_hypothesis_with_status(self):
        """Test creating a hypothesis with status."""
        hyp = self.service.create_hypothesis(self.project["project_id"], {
            "statement": "Test hypothesis",
            "status": "supported",
            "confidence": 0.8,
        })
        assert hyp["status"] == "supported"
        assert hyp["confidence"] == 0.8

    def test_list_hypotheses(self):
        """Test listing hypotheses."""
        self.service.create_hypothesis(self.project["project_id"], {"statement": "H1"})
        self.service.create_hypothesis(self.project["project_id"], {"statement": "H2"})
        hyps = self.service.list_hypotheses(self.project["project_id"])
        assert len(hyps) == 2

    def test_update_hypothesis(self):
        """Test updating a hypothesis."""
        hyp = self.service.create_hypothesis(self.project["project_id"], {"statement": "Old"})
        updated = self.service.update_hypothesis(hyp["hypothesis_id"], {"statement": "New", "status": "supported"})
        assert updated["statement"] == "New"
        assert updated["status"] == "supported"

    def test_link_evidence(self):
        """Test linking evidence to a hypothesis."""
        hyp = self.service.create_hypothesis(self.project["project_id"], {"statement": "Test"})
        linked = self.service.link_evidence(hyp["hypothesis_id"], ["item_001", "item_002"])
        assert "item_001" in linked["evidence_item_ids"]
        assert "item_002" in linked["evidence_item_ids"]

    def test_link_evidence_deduplicates(self):
        """Test that linking evidence deduplicates."""
        hyp = self.service.create_hypothesis(self.project["project_id"], {"statement": "Test"})
        self.service.link_evidence(hyp["hypothesis_id"], ["item_001"])
        linked = self.service.link_evidence(hyp["hypothesis_id"], ["item_001", "item_003"])
        assert linked["evidence_item_ids"].count("item_001") == 1
        assert "item_003" in linked["evidence_item_ids"]
