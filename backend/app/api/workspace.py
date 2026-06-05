"""Research Workspace API router."""
from datetime import datetime
from fastapi import APIRouter, HTTPException
from ..schemas.workspace import (
    CreateProjectRequest, UpdateProjectRequest,
    AddProjectItemRequest, PinItemRequest,
    CreateNoteRequest, UpdateNoteRequest,
    CreateTaskRequest, UpdateTaskRequest,
    CreateHypothesisRequest, UpdateHypothesisRequest, LinkEvidenceRequest,
    DatasetReferenceRequest, ExportRequest, CreateFromTemplateRequest,
    ResearchMemoRequest,
)
from ..services.workspace.workspace_service import workspace_service

router = APIRouter(prefix="/api/v1/workspace", tags=["workspace"])


# ── Dashboard ──────────────────────────────────────────────────────────────

@router.get("/dashboard")
async def get_dashboard():
    """Get workspace dashboard summary."""
    return workspace_service.get_dashboard_summary()


# ── Projects ───────────────────────────────────────────────────────────────

@router.post("/projects")
async def create_project(request: CreateProjectRequest):
    """Create a new research project."""
    try:
        project = workspace_service.create_project(request.model_dump())
        return project
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/projects")
async def list_projects(status: str = None, project_type: str = None, tag: str = None, query: str = None):
    """List research projects with optional filters."""
    filters = {}
    if status:
        filters["status"] = status
    if project_type:
        filters["project_type"] = project_type
    if tag:
        filters["tag"] = tag
    if query:
        filters["query"] = query
    projects = workspace_service.list_projects(filters)
    return {"projects": projects, "total": len(projects)}


@router.get("/projects/{project_id}")
async def get_project(project_id: str):
    """Get project detail with all related data."""
    detail = workspace_service.get_project_detail(project_id)
    if detail.get("status") == "error":
        raise HTTPException(status_code=404, detail=detail.get("error"))
    return detail


@router.patch("/projects/{project_id}")
async def update_project(project_id: str, request: UpdateProjectRequest):
    """Update a research project."""
    project = workspace_service.update_project(project_id, request.model_dump(exclude_unset=True))
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.post("/projects/{project_id}/archive")
async def archive_project(project_id: str):
    """Archive a research project."""
    project = workspace_service.archive_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.delete("/projects/{project_id}")
async def delete_project(project_id: str):
    """Delete a research project."""
    return workspace_service.delete_project(project_id)


# ── Project Items ──────────────────────────────────────────────────────────

@router.post("/projects/{project_id}/items")
async def add_item(project_id: str, request: AddProjectItemRequest):
    """Add an item to a project."""
    item = workspace_service.add_item(project_id, request.model_dump())
    return item


@router.get("/projects/{project_id}/items")
async def list_items(project_id: str, item_type: str = None):
    """List items in a project."""
    items = workspace_service.list_items(project_id, item_type)
    return {"items": items, "total": len(items)}


@router.delete("/projects/{project_id}/items/{item_id}")
async def remove_item(project_id: str, item_id: str):
    """Remove an item from a project."""
    return workspace_service.remove_item(project_id, item_id)


@router.post("/projects/{project_id}/items/{item_id}/pin")
async def pin_item(project_id: str, item_id: str, request: PinItemRequest):
    """Pin or unpin an item."""
    item = workspace_service.pin_item(project_id, item_id, request.pinned)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


# ── Notes ──────────────────────────────────────────────────────────────────

@router.post("/projects/{project_id}/notes")
async def create_note(project_id: str, request: CreateNoteRequest):
    """Create a note in a project."""
    return workspace_service.create_note(project_id, request.model_dump())


@router.get("/projects/{project_id}/notes")
async def list_notes(project_id: str):
    """List notes in a project."""
    notes = workspace_service.list_notes(project_id)
    return {"notes": notes, "total": len(notes)}


@router.patch("/notes/{note_id}")
async def update_note(note_id: str, request: UpdateNoteRequest):
    """Update a note."""
    note = workspace_service.update_note(note_id, request.model_dump(exclude_unset=True))
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@router.delete("/notes/{note_id}")
async def delete_note(note_id: str):
    """Delete a note."""
    return workspace_service.delete_note(note_id)


# ── Tasks ──────────────────────────────────────────────────────────────────

@router.post("/projects/{project_id}/tasks")
async def create_task(project_id: str, request: CreateTaskRequest):
    """Create a task in a project."""
    return workspace_service.create_task(project_id, request.model_dump())


@router.get("/projects/{project_id}/tasks")
async def list_tasks(project_id: str, status: str = None):
    """List tasks in a project."""
    tasks = workspace_service.list_tasks(project_id, status)
    return {"tasks": tasks, "total": len(tasks)}


@router.patch("/tasks/{task_id}")
async def update_task(task_id: str, request: UpdateTaskRequest):
    """Update a task."""
    task = workspace_service.update_task(task_id, request.model_dump(exclude_unset=True))
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/tasks/{task_id}/complete")
async def complete_task(task_id: str):
    """Mark a task as completed."""
    task = workspace_service.complete_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


# ── Hypotheses ─────────────────────────────────────────────────────────────

@router.post("/projects/{project_id}/hypotheses")
async def create_hypothesis(project_id: str, request: CreateHypothesisRequest):
    """Create a hypothesis in a project."""
    return workspace_service.create_hypothesis(project_id, request.model_dump())


@router.get("/projects/{project_id}/hypotheses")
async def list_hypotheses(project_id: str):
    """List hypotheses in a project."""
    hypotheses = workspace_service.list_hypotheses(project_id)
    return {"hypotheses": hypotheses, "total": len(hypotheses)}


@router.patch("/hypotheses/{hypothesis_id}")
async def update_hypothesis(hypothesis_id: str, request: UpdateHypothesisRequest):
    """Update a hypothesis."""
    hypothesis = workspace_service.update_hypothesis(hypothesis_id, request.model_dump(exclude_unset=True))
    if not hypothesis:
        raise HTTPException(status_code=404, detail="Hypothesis not found")
    return hypothesis


@router.post("/hypotheses/{hypothesis_id}/evidence")
async def link_evidence(hypothesis_id: str, request: LinkEvidenceRequest):
    """Link evidence items to a hypothesis."""
    hypothesis = workspace_service.link_evidence(hypothesis_id, request.item_ids)
    if not hypothesis:
        raise HTTPException(status_code=404, detail="Hypothesis not found")
    return hypothesis


# ── Datasets ───────────────────────────────────────────────────────────────

@router.post("/projects/{project_id}/datasets")
async def add_dataset(project_id: str, request: DatasetReferenceRequest):
    """Add a dataset reference to a project."""
    return workspace_service.add_dataset_reference(project_id, request.model_dump())


@router.get("/projects/{project_id}/datasets")
async def list_datasets(project_id: str):
    """List dataset references in a project."""
    datasets = workspace_service.list_dataset_references(project_id)
    return {"datasets": datasets, "total": len(datasets)}


# ── Timeline ───────────────────────────────────────────────────────────────

@router.get("/projects/{project_id}/timeline")
async def get_timeline(project_id: str, limit: int = 100):
    """Get project timeline."""
    timeline = workspace_service.get_timeline(project_id, limit)
    return {"timeline": timeline}


# ── Templates ──────────────────────────────────────────────────────────────

@router.get("/templates")
async def list_templates():
    """List available project templates."""
    templates = workspace_service.list_templates()
    return {"templates": templates}


@router.post("/templates/{template_id}/create")
async def create_from_template(template_id: str, request: CreateFromTemplateRequest):
    """Create a project from a template."""
    try:
        project = workspace_service.create_project_from_template(template_id, request.model_dump())
        return project
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── AI Context ─────────────────────────────────────────────────────────────

@router.get("/projects/{project_id}/ai-context")
async def get_ai_context(project_id: str):
    """Get AI context for a project."""
    context = workspace_service.build_project_context(project_id)
    if context.get("status") == "error":
        raise HTTPException(status_code=404, detail=context.get("warnings", ["Project not found"])[0])
    return context


@router.post("/projects/{project_id}/research-memo")
async def generate_research_memo(project_id: str, request: ResearchMemoRequest):
    """Generate a research memo for a project."""
    result = workspace_service.generate_research_memo(project_id, request.model_dump())
    if result.get("status") == "error":
        raise HTTPException(status_code=404, detail=result.get("error"))
    return result


# ── Export ──────────────────────────────────────────────────────────────────

@router.post("/projects/{project_id}/export")
async def export_project(project_id: str, request: ExportRequest):
    """Export a project."""
    if request.format == "html":
        result = workspace_service.export_project_html(project_id, request.model_dump())
    else:
        result = workspace_service.export_project_markdown(project_id, request.model_dump())
    if result.get("status") == "error":
        raise HTTPException(status_code=404, detail=result.get("error"))
    return result
