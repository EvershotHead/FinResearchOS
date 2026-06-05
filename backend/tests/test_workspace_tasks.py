"""Tests for workspace task operations."""
import pytest
from app.services.workspace.workspace_service import WorkspaceService


class TestWorkspaceTasks:
    """Test task operations."""

    def setup_method(self):
        self.service = WorkspaceService()
        self.project = self.service.create_project({"title": "Test Project"})

    def test_create_task(self):
        """Test creating a task."""
        task = self.service.create_task(self.project["project_id"], {
            "title": "Run Backtest",
            "description": "Run momentum rotation backtest",
            "priority": "high",
        })
        assert task["title"] == "Run Backtest"
        assert task["status"] == "todo"
        assert task["priority"] == "high"

    def test_list_tasks(self):
        """Test listing tasks."""
        self.service.create_task(self.project["project_id"], {"title": "Task 1"})
        self.service.create_task(self.project["project_id"], {"title": "Task 2"})
        tasks = self.service.list_tasks(self.project["project_id"])
        assert len(tasks) == 2

    def test_list_tasks_filter_status(self):
        """Test listing tasks with status filter."""
        t1 = self.service.create_task(self.project["project_id"], {"title": "Todo"})
        t2 = self.service.create_task(self.project["project_id"], {"title": "Doing"})
        self.service.update_task(t2["task_id"], {"status": "doing"})
        todo_tasks = self.service.list_tasks(self.project["project_id"], "todo")
        assert len(todo_tasks) == 1

    def test_update_task(self):
        """Test updating a task."""
        task = self.service.create_task(self.project["project_id"], {"title": "Old"})
        updated = self.service.update_task(task["task_id"], {"title": "New", "status": "doing"})
        assert updated["title"] == "New"
        assert updated["status"] == "doing"

    def test_complete_task(self):
        """Test completing a task."""
        task = self.service.create_task(self.project["project_id"], {"title": "To Complete"})
        completed = self.service.complete_task(task["task_id"])
        assert completed["status"] == "done"
        assert completed["completed_at"] is not None

    def test_complete_task_writes_timeline(self):
        """Test that completing a task writes a timeline event."""
        task = self.service.create_task(self.project["project_id"], {"title": "Timeline Test"})
        self.service.complete_task(task["task_id"])
        timeline = self.service.get_timeline(self.project["project_id"])
        assert any(e["event_type"] == "task_completed" for e in timeline)
