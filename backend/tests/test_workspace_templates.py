"""Tests for workspace template operations."""
import pytest
from app.services.workspace.workspace_service import WorkspaceService


class TestWorkspaceTemplates:
    """Test template operations."""

    def setup_method(self):
        self.service = WorkspaceService()

    def test_list_templates(self):
        """Test listing templates."""
        templates = self.service.list_templates()
        assert len(templates) >= 7
        ids = [t["template_id"] for t in templates]
        assert "backtest_research" in ids
        assert "factor_research" in ids
        assert "macro_research" in ids

    def test_create_from_template(self):
        """Test creating a project from template."""
        project = self.service.create_project_from_template("backtest_research", {
            "title": "Momentum Backtest Research",
        })
        assert project["title"] == "Momentum Backtest Research"
        assert project["project_type"] == "backtest_research"

    def test_create_from_template_generates_tasks(self):
        """Test that template creates default tasks."""
        project = self.service.create_project_from_template("backtest_research", {"title": "Test"})
        tasks = self.service.list_tasks(project["project_id"])
        assert len(tasks) >= 1

    def test_create_from_template_generates_hypotheses(self):
        """Test that template creates default hypotheses."""
        project = self.service.create_project_from_template("backtest_research", {"title": "Test"})
        hyps = self.service.list_hypotheses(project["project_id"])
        assert len(hyps) >= 1

    def test_create_from_unknown_template(self):
        """Test creating from unknown template raises error."""
        with pytest.raises(ValueError):
            self.service.create_project_from_template("unknown", {"title": "Test"})

    def test_create_from_multi_module_template(self):
        """Test creating from multi-module template."""
        project = self.service.create_project_from_template("multi_module_research", {
            "title": "Comprehensive Study",
            "tags": ["custom_tag"],
        })
        assert "custom_tag" in project["tags"]
