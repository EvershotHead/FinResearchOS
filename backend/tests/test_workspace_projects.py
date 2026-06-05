"""Tests for workspace project operations."""
import pytest
from app.services.workspace.workspace_service import WorkspaceService


class TestWorkspaceProjects:
    """Test project CRUD operations."""

    def setup_method(self):
        self.service = WorkspaceService()

    def test_create_project(self):
        """Test creating a project."""
        project = self.service.create_project({"title": "Test Project", "description": "A test project"})
        assert project["title"] == "Test Project"
        assert project["status"] == "active"
        assert "project_id" in project

    def test_get_project(self):
        """Test getting a project."""
        project = self.service.create_project({"title": "Test"})
        loaded = self.service.get_project(project["project_id"])
        assert loaded is not None
        assert loaded["title"] == "Test"

    def test_get_nonexistent_project(self):
        """Test getting nonexistent project returns None."""
        result = self.service.get_project("nonexistent")
        assert result is None

    def test_update_project(self):
        """Test updating a project."""
        project = self.service.create_project({"title": "Old Title"})
        updated = self.service.update_project(project["project_id"], {"title": "New Title"})
        assert updated["title"] == "New Title"

    def test_archive_project(self):
        """Test archiving a project."""
        project = self.service.create_project({"title": "Test"})
        archived = self.service.archive_project(project["project_id"])
        assert archived["status"] == "archived"
        assert archived["archived_at"] is not None

    def test_delete_project(self):
        """Test deleting a project."""
        project = self.service.create_project({"title": "Test"})
        self.service.delete_project(project["project_id"])
        assert self.service.get_project(project["project_id"]) is None

    def test_list_projects(self):
        """Test listing projects."""
        self.service.create_project({"title": "Project 1"})
        self.service.create_project({"title": "Project 2"})
        projects = self.service.list_projects()
        assert len(projects) >= 2

    def test_list_projects_filter_status(self):
        """Test listing projects with status filter."""
        self.service.create_project({"title": "Active"})
        p2 = self.service.create_project({"title": "Archived"})
        self.service.archive_project(p2["project_id"])
        active = self.service.list_projects({"status": "active"})
        assert all(p["status"] == "active" for p in active)

    def test_list_projects_filter_type(self):
        """Test listing projects with type filter."""
        self.service.create_project({"title": "Backtest", "project_type": "backtest_research"})
        self.service.create_project({"title": "Macro", "project_type": "macro_research"})
        backtests = self.service.list_projects({"project_type": "backtest_research"})
        assert all(p["project_type"] == "backtest_research" for p in backtests)

    def test_list_projects_filter_tag(self):
        """Test listing projects with tag filter."""
        self.service.create_project({"title": "Tagged", "tags": ["macro", "backtest"]})
        filtered = self.service.list_projects({"tag": "macro"})
        assert len(filtered) >= 1

    def test_list_projects_filter_query(self):
        """Test listing projects with query filter."""
        self.service.create_project({"title": "宏观轮动研究"})
        self.service.create_project({"title": "因子分析"})
        results = self.service.list_projects({"query": "宏观"})
        assert any("宏观" in p["title"] for p in results)
