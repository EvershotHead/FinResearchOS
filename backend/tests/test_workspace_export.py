"""Tests for workspace export operations."""
import pytest
from app.services.workspace.workspace_service import WorkspaceService


class TestWorkspaceExport:
    """Test export operations."""

    def setup_method(self):
        self.service = WorkspaceService()
        self.project = self.service.create_project({"title": "Export Test Project"})

    def test_export_markdown(self):
        """Test exporting project as markdown."""
        result = self.service.export_project_markdown(self.project["project_id"])
        assert result["format"] == "markdown"
        assert "Export Test Project" in result["content"]
        assert "风险声明" in result["content"]

    def test_export_markdown_with_notes(self):
        """Test export includes notes."""
        self.service.create_note(self.project["project_id"], {"title": "Test Note", "content_markdown": "Note content"})
        result = self.service.export_project_markdown(self.project["project_id"])
        assert "Test Note" in result["content"]

    def test_export_markdown_with_tasks(self):
        """Test export includes tasks."""
        self.service.create_task(self.project["project_id"], {"title": "Test Task"})
        result = self.service.export_project_markdown(self.project["project_id"])
        assert "Test Task" in result["content"]

    def test_export_markdown_with_hypotheses(self):
        """Test export includes hypotheses."""
        self.service.create_hypothesis(self.project["project_id"], {"statement": "Test Hypothesis"})
        result = self.service.export_project_markdown(self.project["project_id"])
        assert "Test Hypothesis" in result["content"]

    def test_export_html(self):
        """Test exporting project as HTML."""
        result = self.service.export_project_html(self.project["project_id"])
        assert result["format"] == "html"
        assert "<!DOCTYPE html>" in result["content"]

    def test_export_empty_project(self):
        """Test exporting empty project."""
        result = self.service.export_project_markdown(self.project["project_id"])
        assert result["format"] == "markdown"
        assert len(result["content"]) > 0

    def test_export_nonexistent_project(self):
        """Test exporting nonexistent project."""
        result = self.service.export_project_markdown("nonexistent")
        assert result["status"] == "error"
