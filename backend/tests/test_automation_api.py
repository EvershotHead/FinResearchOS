"""Tests for automation API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestAutomationDashboard:
    """Test dashboard endpoint."""

    def test_get_dashboard(self):
        """Test getting dashboard."""
        response = client.get("/api/v1/automation/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data


class TestAutomationTaskTypes:
    """Test task types endpoint."""

    def test_get_task_types(self):
        """Test getting task types."""
        response = client.get("/api/v1/automation/task-types")
        assert response.status_code == 200
        data = response.json()
        assert "task_types" in data
        assert len(data["task_types"]) >= 12


class TestAutomationTasks:
    """Test task API endpoints."""

    def test_create_task(self):
        """Test creating a task."""
        response = client.post("/api/v1/automation/tasks", json={
            "name": "API Test Task",
            "task_type": "data_quality_check",
            "schedule": {"schedule_type": "manual"},
        })
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "API Test Task"
        assert "task_id" in data

    def test_list_tasks(self):
        """Test listing tasks."""
        response = client.get("/api/v1/automation/tasks")
        assert response.status_code == 200
        data = response.json()
        assert "tasks" in data

    def test_get_task(self):
        """Test getting a task."""
        create_res = client.post("/api/v1/automation/tasks", json={
            "name": "Detail Test",
            "task_type": "data_quality_check",
        })
        task_id = create_res.json()["task_id"]

        response = client.get(f"/api/v1/automation/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["task"]["name"] == "Detail Test"

    def test_update_task(self):
        """Test updating a task."""
        create_res = client.post("/api/v1/automation/tasks", json={"name": "Old", "task_type": "data_quality_check"})
        task_id = create_res.json()["task_id"]

        response = client.patch(f"/api/v1/automation/tasks/{task_id}", json={"name": "New"})
        assert response.status_code == 200
        assert response.json()["name"] == "New"

    def test_enable_disable_task(self):
        """Test enabling and disabling a task."""
        create_res = client.post("/api/v1/automation/tasks", json={"name": "Toggle", "task_type": "data_quality_check"})
        task_id = create_res.json()["task_id"]

        # Disable
        response = client.post(f"/api/v1/automation/tasks/{task_id}/disable")
        assert response.status_code == 200
        assert response.json()["status"] == "disabled"

        # Enable
        response = client.post(f"/api/v1/automation/tasks/{task_id}/enable")
        assert response.status_code == 200
        assert response.json()["status"] == "enabled"


class TestAutomationRun:
    """Test run API endpoints."""

    def test_run_task(self):
        """Test running a task."""
        create_res = client.post("/api/v1/automation/tasks", json={
            "name": "Run Test",
            "task_type": "data_quality_check",
        })
        task_id = create_res.json()["task_id"]

        response = client.post(f"/api/v1/automation/tasks/{task_id}/run")
        assert response.status_code == 200
        assert response.json()["status"] in ("success", "failed")

    def test_list_runs(self):
        """Test listing runs."""
        response = client.get("/api/v1/automation/runs")
        assert response.status_code == 200
        assert "runs" in response.json()

    def test_get_run(self):
        """Test getting a run."""
        # Create and run a task
        create_res = client.post("/api/v1/automation/tasks", json={"name": "Run Detail", "task_type": "data_quality_check"})
        task_id = create_res.json()["task_id"]
        run_res = client.post(f"/api/v1/automation/tasks/{task_id}/run")
        run_id = run_res.json()["run_id"]

        response = client.get(f"/api/v1/automation/runs/{run_id}")
        assert response.status_code == 200

    def test_get_run_logs(self):
        """Test getting run logs."""
        create_res = client.post("/api/v1/automation/tasks", json={"name": "Log Test", "task_type": "data_quality_check"})
        task_id = create_res.json()["task_id"]
        run_res = client.post(f"/api/v1/automation/tasks/{task_id}/run")
        run_id = run_res.json()["run_id"]

        response = client.get(f"/api/v1/automation/runs/{run_id}/logs")
        assert response.status_code == 200
        assert "logs" in response.json()


class TestAutomationTemplates:
    """Test template API endpoints."""

    def test_list_templates(self):
        """Test listing templates."""
        response = client.get("/api/v1/automation/templates")
        assert response.status_code == 200
        data = response.json()
        assert "templates" in data
        assert len(data["templates"]) >= 5

    def test_create_from_template(self):
        """Test creating from template."""
        response = client.post("/api/v1/automation/templates/daily_data_update/create", json={
            "name": "My Daily Update",
        })
        assert response.status_code == 200
        assert response.json()["name"] == "My Daily Update"


class TestAutomationWorkflows:
    """Test workflow API endpoints."""

    def test_create_workflow(self):
        """Test creating a workflow."""
        response = client.post("/api/v1/automation/workflows", json={
            "name": "Test Workflow",
            "steps": [
                {"step_id": "s1", "name": "Step 1", "task_type": "data_quality_check"},
            ],
        })
        assert response.status_code == 200
        assert response.json()["name"] == "Test Workflow"

    def test_list_workflows(self):
        """Test listing workflows."""
        response = client.get("/api/v1/automation/workflows")
        assert response.status_code == 200
        assert "workflows" in response.json()


class TestAutomationNotifications:
    """Test notification API endpoints."""

    def test_list_notifications(self):
        """Test listing notifications."""
        response = client.get("/api/v1/automation/notifications")
        assert response.status_code == 200
        assert "notifications" in response.json()
        assert "unread_count" in response.json()
