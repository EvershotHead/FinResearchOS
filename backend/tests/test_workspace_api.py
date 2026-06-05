"""Tests for workspace API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestWorkspaceDashboard:
    """Test dashboard endpoint."""

    def test_get_dashboard(self):
        """Test getting dashboard."""
        response = client.get("/api/v1/workspace/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert "recent_projects" in data


class TestWorkspaceProjects:
    """Test project API endpoints."""

    def test_create_project(self):
        """Test creating a project."""
        response = client.post("/api/v1/workspace/projects", json={
            "title": "API Test Project",
            "description": "Created via API",
            "project_type": "backtest_research",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "API Test Project"
        assert "project_id" in data

    def test_list_projects(self):
        """Test listing projects."""
        response = client.get("/api/v1/workspace/projects")
        assert response.status_code == 200
        data = response.json()
        assert "projects" in data

    def test_get_project(self):
        """Test getting a project."""
        # Create first
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Detail Test"})
        project_id = create_res.json()["project_id"]

        response = client.get(f"/api/v1/workspace/projects/{project_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["project"]["title"] == "Detail Test"

    def test_update_project(self):
        """Test updating a project."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Old"})
        project_id = create_res.json()["project_id"]

        response = client.patch(f"/api/v1/workspace/projects/{project_id}", json={"title": "New"})
        assert response.status_code == 200
        assert response.json()["title"] == "New"

    def test_archive_project(self):
        """Test archiving a project."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Archive Me"})
        project_id = create_res.json()["project_id"]

        response = client.post(f"/api/v1/workspace/projects/{project_id}/archive")
        assert response.status_code == 200
        assert response.json()["status"] == "archived"


class TestWorkspaceItems:
    """Test item API endpoints."""

    def test_add_item(self):
        """Test adding an item."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Item Test"})
        project_id = create_res.json()["project_id"]

        response = client.post(f"/api/v1/workspace/projects/{project_id}/items", json={
            "item_type": "backtest_run",
            "title": "Test Run",
            "source_run_id": "nonexistent",
        })
        assert response.status_code == 200
        assert response.json()["item_type"] == "backtest_run"

    def test_list_items(self):
        """Test listing items."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "List Items"})
        project_id = create_res.json()["project_id"]

        response = client.get(f"/api/v1/workspace/projects/{project_id}/items")
        assert response.status_code == 200
        assert "items" in response.json()


class TestWorkspaceNotes:
    """Test note API endpoints."""

    def test_create_note(self):
        """Test creating a note."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Note Test"})
        project_id = create_res.json()["project_id"]

        response = client.post(f"/api/v1/workspace/projects/{project_id}/notes", json={
            "title": "Test Note",
            "content_markdown": "## Test\nContent here",
        })
        assert response.status_code == 200
        assert response.json()["title"] == "Test Note"

    def test_list_notes(self):
        """Test listing notes."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "List Notes"})
        project_id = create_res.json()["project_id"]

        response = client.get(f"/api/v1/workspace/projects/{project_id}/notes")
        assert response.status_code == 200
        assert "notes" in response.json()


class TestWorkspaceTasks:
    """Test task API endpoints."""

    def test_create_task(self):
        """Test creating a task."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Task Test"})
        project_id = create_res.json()["project_id"]

        response = client.post(f"/api/v1/workspace/projects/{project_id}/tasks", json={
            "title": "Test Task",
            "priority": "high",
        })
        assert response.status_code == 200
        assert response.json()["title"] == "Test Task"

    def test_complete_task(self):
        """Test completing a task."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Complete Test"})
        project_id = create_res.json()["project_id"]
        task_res = client.post(f"/api/v1/workspace/projects/{project_id}/tasks", json={"title": "Complete Me"})
        task_id = task_res.json()["task_id"]

        response = client.post(f"/api/v1/workspace/tasks/{task_id}/complete")
        assert response.status_code == 200
        assert response.json()["status"] == "done"


class TestWorkspaceHypotheses:
    """Test hypothesis API endpoints."""

    def test_create_hypothesis(self):
        """Test creating a hypothesis."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Hyp Test"})
        project_id = create_res.json()["project_id"]

        response = client.post(f"/api/v1/workspace/projects/{project_id}/hypotheses", json={
            "statement": "Factor X has predictive power",
        })
        assert response.status_code == 200
        assert response.json()["statement"] == "Factor X has predictive power"


class TestWorkspaceTimeline:
    """Test timeline API endpoints."""

    def test_get_timeline(self):
        """Test getting timeline."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Timeline Test"})
        project_id = create_res.json()["project_id"]

        response = client.get(f"/api/v1/workspace/projects/{project_id}/timeline")
        assert response.status_code == 200
        assert "timeline" in response.json()


class TestWorkspaceTemplates:
    """Test template API endpoints."""

    def test_list_templates(self):
        """Test listing templates."""
        response = client.get("/api/v1/workspace/templates")
        assert response.status_code == 200
        data = response.json()
        assert "templates" in data
        assert len(data["templates"]) >= 7

    def test_create_from_template(self):
        """Test creating from template."""
        response = client.post("/api/v1/workspace/templates/backtest_research/create", json={
            "title": "Template Test",
        })
        assert response.status_code == 200
        assert response.json()["title"] == "Template Test"


class TestWorkspaceExport:
    """Test export API endpoints."""

    def test_export_markdown(self):
        """Test exporting as markdown."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Export Test"})
        project_id = create_res.json()["project_id"]

        response = client.post(f"/api/v1/workspace/projects/{project_id}/export", json={
            "format": "markdown",
        })
        assert response.status_code == 200
        assert "content" in response.json()
        assert response.json()["format"] == "markdown"


class TestWorkspaceAIContext:
    """Test AI context API endpoints."""

    def test_get_ai_context(self):
        """Test getting AI context."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "AI Test"})
        project_id = create_res.json()["project_id"]

        response = client.get(f"/api/v1/workspace/projects/{project_id}/ai-context")
        assert response.status_code == 200
        assert "context_summary" in response.json()

    def test_generate_research_memo(self):
        """Test generating research memo."""
        create_res = client.post("/api/v1/workspace/projects", json={"title": "Memo Test"})
        project_id = create_res.json()["project_id"]

        response = client.post(f"/api/v1/workspace/projects/{project_id}/research-memo", json={
            "provider": "mock",
        })
        assert response.status_code == 200
        assert "content" in response.json()
