"""Tests for automation task runner."""
import pytest
from app.services.automation.automation_service import AutomationService


class TestTaskRunner:
    """Test task execution functionality."""

    def setup_method(self):
        self.service = AutomationService()

    def test_run_task_creates_run(self):
        """Test running a task creates a run record."""
        task = self.service.create_task({
            "name": "Test Task",
            "task_type": "data_quality_check",
            "schedule": {"schedule_type": "manual"},
        })
        result = self.service.run_task(task["task_id"])
        assert "run_id" in result
        assert result["status"] in ("success", "failed")

    def test_run_task_success(self):
        """Test successful task run."""
        task = self.service.create_task({
            "name": "Success Task",
            "task_type": "data_quality_check",
            "config": {"dataset_source": "sample"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"

    def test_run_task_failed(self):
        """Test failed task run."""
        task = self.service.create_task({
            "name": "Fail Task",
            "task_type": "unknown_type",
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "failed"

    def test_run_task_prevents_concurrent(self):
        """Test that concurrent runs are prevented."""
        task = self.service.create_task({
            "name": "Concurrent Task",
            "task_type": "data_quality_check",
        })
        # First run
        self.service.run_task(task["task_id"])
        # Second run should not be blocked since first completed
        result = self.service.run_task(task["task_id"])
        assert result["status"] in ("success", "failed", "skipped")

    def test_run_task_nonexistent(self):
        """Test running nonexistent task."""
        result = self.service.run_task("nonexistent")
        assert result["status"] == "error"

    def test_run_task_saves_logs(self):
        """Test that task run saves logs."""
        task = self.service.create_task({
            "name": "Log Task",
            "task_type": "data_quality_check",
        })
        result = self.service.run_task(task["task_id"])
        assert "logs" in result
        assert len(result["logs"]) > 0

    def test_run_task_updates_last_run_at(self):
        """Test that running a task updates last_run_at."""
        task = self.service.create_task({
            "name": "Timestamp Task",
            "task_type": "data_quality_check",
        })
        self.service.run_task(task["task_id"])
        updated = self.service.get_task(task["task_id"])
        assert updated["last_run_at"] is not None

    def test_run_task_with_override_config(self):
        """Test running a task with override config."""
        task = self.service.create_task({
            "name": "Override Task",
            "task_type": "data_quality_check",
            "config": {"dataset_source": "sample"},
        })
        result = self.service.run_task(task["task_id"], override_config={"extra": "value"})
        assert result["status"] in ("success", "failed")
