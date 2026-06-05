"""Tests for automation workflow engine."""
import pytest
from app.services.automation.automation_service import AutomationService


class TestWorkflowEngine:
    """Test workflow execution functionality."""

    def setup_method(self):
        self.service = AutomationService()

    def test_create_workflow(self):
        """Test creating a workflow."""
        workflow = self.service.create_workflow({
            "name": "Test Workflow",
            "steps": [
                {"step_id": "step1", "name": "Step 1", "task_type": "data_quality_check"},
                {"step_id": "step2", "name": "Step 2", "task_type": "macro_analysis", "depends_on": ["step1"]},
            ],
        })
        assert workflow["name"] == "Test Workflow"
        assert len(workflow["steps"]) == 2

    def test_list_workflows(self):
        """Test listing workflows."""
        self.service.create_workflow({"name": "WF 1", "steps": []})
        self.service.create_workflow({"name": "WF 2", "steps": []})
        workflows = self.service.list_workflows()
        assert len(workflows) >= 2

    def test_run_workflow(self):
        """Test running a workflow."""
        workflow = self.service.create_workflow({
            "name": "Run Test",
            "steps": [
                {"step_id": "s1", "name": "Step 1", "task_type": "data_quality_check", "config": {}},
                {"step_id": "s2", "name": "Step 2", "task_type": "macro_analysis", "config": {}, "depends_on": ["s1"]},
            ],
        })
        result = self.service.run_workflow(workflow["workflow_id"])
        assert result["status"] in ("success", "partial_success", "failed")
        assert len(result["step_runs"]) == 2

    def test_workflow_respects_dependencies(self):
        """Test workflow respects step dependencies."""
        workflow = self.service.create_workflow({
            "name": "Dep Test",
            "steps": [
                {"step_id": "s2", "name": "Step 2", "task_type": "macro_analysis", "depends_on": ["s1"]},
                {"step_id": "s1", "name": "Step 1", "task_type": "data_quality_check"},
            ],
        })
        result = self.service.run_workflow(workflow["workflow_id"])
        # s1 should run before s2
        step_ids = [s["step_id"] for s in result["step_runs"]]
        assert step_ids.index("s1") < step_ids.index("s2")

    def test_workflow_continue_on_failure(self):
        """Test workflow continues when continue_on_failure is set."""
        workflow = self.service.create_workflow({
            "name": "Continue Test",
            "steps": [
                {"step_id": "s1", "name": "Fail Step", "task_type": "unknown_type"},
                {"step_id": "s2", "name": "Continue Step", "task_type": "data_quality_check", "depends_on": ["s1"], "continue_on_failure": True},
            ],
        })
        result = self.service.run_workflow(workflow["workflow_id"])
        # s2 should still run
        assert len(result["step_runs"]) == 2

    def test_workflow_run_nonexistent(self):
        """Test running nonexistent workflow."""
        result = self.service.run_workflow("nonexistent")
        assert result["status"] == "error"

    def test_get_workflow_run(self):
        """Test getting workflow run result."""
        workflow = self.service.create_workflow({
            "name": "Get Test",
            "steps": [{"step_id": "s1", "name": "Step 1", "task_type": "data_quality_check"}],
        })
        run = self.service.run_workflow(workflow["workflow_id"])
        loaded = self.service.get_workflow_run(run["workflow_run_id"])
        assert loaded is not None
        assert loaded["workflow_run_id"] == run["workflow_run_id"]
