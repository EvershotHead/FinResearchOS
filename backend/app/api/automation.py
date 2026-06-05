"""Automation & Scheduler API router."""
from datetime import datetime
from fastapi import APIRouter, HTTPException
from ..schemas.automation import (
    CreateTaskRequest, UpdateTaskRequest, RunTaskRequest,
    CreateWorkflowRequest, CreateFromTemplateRequest,
)
from ..services.automation.automation_service import automation_service

router = APIRouter(prefix="/api/v1/automation", tags=["automation"])


# ── Dashboard ──────────────────────────────────────────────────────────────

@router.get("/dashboard")
async def get_dashboard():
    """Get automation dashboard summary."""
    return automation_service.get_dashboard()


# ── Task Types ─────────────────────────────────────────────────────────────

@router.get("/task-types")
async def get_task_types():
    """Get available task types."""
    return {"task_types": automation_service.get_task_types()}


# ── Tasks ──────────────────────────────────────────────────────────────────

@router.post("/tasks")
async def create_task(request: CreateTaskRequest):
    """Create an automation task."""
    result = automation_service.create_task(request.model_dump())
    if result.get("status") == "error":
        raise HTTPException(status_code=400, detail=result.get("errors"))
    return result


@router.get("/tasks")
async def list_tasks(status: str = None, task_type: str = None, tag: str = None, query: str = None, workspace_project_id: str = None):
    """List automation tasks."""
    filters = {}
    if status:
        filters["status"] = status
    if task_type:
        filters["task_type"] = task_type
    if tag:
        filters["tag"] = tag
    if query:
        filters["query"] = query
    if workspace_project_id:
        filters["workspace_project_id"] = workspace_project_id
    tasks = automation_service.list_tasks(filters)
    return {"tasks": tasks, "total": len(tasks)}


@router.get("/tasks/{task_id}")
async def get_task(task_id: str):
    """Get task detail."""
    detail = automation_service.get_task_detail(task_id)
    if detail.get("status") == "error":
        raise HTTPException(status_code=404, detail=detail.get("error"))
    return detail


@router.patch("/tasks/{task_id}")
async def update_task(task_id: str, request: UpdateTaskRequest):
    """Update a task."""
    task = automation_service.update_task(task_id, request.model_dump(exclude_unset=True))
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/tasks/{task_id}/enable")
async def enable_task(task_id: str):
    """Enable a task."""
    task = automation_service.enable_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/tasks/{task_id}/disable")
async def disable_task(task_id: str):
    """Disable a task."""
    task = automation_service.disable_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: str):
    """Delete a task."""
    return automation_service.delete_task(task_id)


@router.post("/tasks/{task_id}/run")
async def run_task(task_id: str, request: RunTaskRequest = None):
    """Run a task manually."""
    if request is None:
        request = RunTaskRequest()
    result = automation_service.run_task(task_id, "manual", request.override_config)
    if result.get("status") == "error":
        raise HTTPException(status_code=400, detail=result.get("error"))
    return result


# ── Runs ───────────────────────────────────────────────────────────────────

@router.get("/runs")
async def list_runs(task_id: str = None, status: str = None, from_date: str = None, to_date: str = None):
    """List automation runs."""
    filters = {}
    if task_id:
        filters["task_id"] = task_id
    if status:
        filters["status"] = status
    if from_date:
        filters["from_date"] = from_date
    if to_date:
        filters["to_date"] = to_date
    runs = automation_service.list_runs(filters)
    return {"runs": runs, "total": len(runs)}


@router.get("/runs/{run_id}")
async def get_run(run_id: str):
    """Get run detail."""
    run = automation_service.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.get("/runs/{run_id}/logs")
async def get_run_logs(run_id: str):
    """Get run logs."""
    logs = automation_service.get_run_logs(run_id)
    return {"run_id": run_id, "logs": logs}


@router.post("/runs/{run_id}/cancel")
async def cancel_run(run_id: str):
    """Cancel a running task."""
    result = automation_service.cancel_run(run_id)
    if result.get("status") == "error":
        raise HTTPException(status_code=400, detail=result.get("error"))
    return result


# ── Templates ──────────────────────────────────────────────────────────────

@router.get("/templates")
async def list_templates():
    """List automation templates."""
    return {"templates": automation_service.list_templates()}


@router.post("/templates/{template_id}/create")
async def create_from_template(template_id: str, request: CreateFromTemplateRequest):
    """Create a task from a template."""
    result = automation_service.create_from_template(template_id, request.model_dump())
    if result.get("status") == "error":
        raise HTTPException(status_code=404, detail=result.get("error"))
    return result


# ── Workflows ──────────────────────────────────────────────────────────────

@router.post("/workflows")
async def create_workflow(request: CreateWorkflowRequest):
    """Create a workflow."""
    return automation_service.create_workflow(request.model_dump())


@router.get("/workflows")
async def list_workflows():
    """List workflows."""
    return {"workflows": automation_service.list_workflows()}


@router.get("/workflows/{workflow_id}")
async def get_workflow(workflow_id: str):
    """Get workflow detail."""
    workflow = automation_service.get_workflow(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


@router.post("/workflows/{workflow_id}/run")
async def run_workflow(workflow_id: str):
    """Run a workflow."""
    result = automation_service.run_workflow(workflow_id)
    if result.get("status") == "error":
        raise HTTPException(status_code=400, detail=result.get("error"))
    return result


@router.get("/workflow-runs/{workflow_run_id}")
async def get_workflow_run(workflow_run_id: str):
    """Get workflow run detail."""
    result = automation_service.get_workflow_run(workflow_run_id)
    if not result:
        raise HTTPException(status_code=404, detail="Workflow run not found")
    return result


# ── Notifications ──────────────────────────────────────────────────────────

@router.get("/notifications")
async def list_notifications(task_id: str = None, status: str = None, level: str = None):
    """List notifications."""
    filters = {}
    if task_id:
        filters["task_id"] = task_id
    if status:
        filters["status"] = status
    if level:
        filters["level"] = level
    notifications = automation_service.get_notifications(filters)
    unread = len([n for n in notifications if n.get("status") == "unread"])
    return {"notifications": notifications, "total": len(notifications), "unread_count": unread}


@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(notification_id: str):
    """Mark a notification as read."""
    result = automation_service.mark_notification_read(notification_id)
    if not result:
        raise HTTPException(status_code=404, detail="Notification not found")
    return result


@router.post("/notifications/read-all")
async def mark_all_notifications_read():
    """Mark all notifications as read."""
    return automation_service.mark_all_notifications_read()
