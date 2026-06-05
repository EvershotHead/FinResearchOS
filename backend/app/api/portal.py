"""Portal & System Integration API router."""
from datetime import datetime
from fastapi import APIRouter, HTTPException
from ..schemas.portal import PortalSettingsUpdate
from ..services.portal.portal_service import portal_service

router = APIRouter(prefix="/api/v1/portal", tags=["portal"])


# ── Dashboard ──────────────────────────────────────────────────────────────

@router.get("/dashboard")
async def get_dashboard():
    """Get portal dashboard."""
    return portal_service.get_dashboard()


# ── Modules ────────────────────────────────────────────────────────────────

@router.get("/modules")
async def list_modules():
    """List all modules."""
    return {"modules": portal_service.list_modules()}


@router.get("/modules/{module_id}")
async def get_module(module_id: str):
    """Get module by ID."""
    module = portal_service.get_module(module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    return module


# ── Navigation ─────────────────────────────────────────────────────────────

@router.get("/navigation")
async def get_navigation():
    """Get navigation tree."""
    return {"groups": portal_service.get_navigation_tree()}


# ── System ─────────────────────────────────────────────────────────────────

@router.get("/system-overview")
async def get_system_overview():
    """Get system overview."""
    return portal_service.get_system_overview()


@router.get("/research-flow")
async def get_research_flow():
    """Get research flow map."""
    return portal_service.get_research_flow()


# ── Activity ───────────────────────────────────────────────────────────────

@router.get("/activity")
async def get_activity(limit: int = 50):
    """Get recent activity."""
    dashboard = portal_service.get_dashboard()
    return {"activities": dashboard.get("recent_activity", [])[:limit], "total": len(dashboard.get("recent_activity", []))}


# ── Search ─────────────────────────────────────────────────────────────────

@router.get("/search")
async def global_search(q: str = "", type: str = None, module: str = None, limit: int = 20):
    """Global search."""
    results = portal_service.search(q, result_type=type, module=module, limit=min(limit, 50))
    return {"query": q, "results": results, "total": len(results)}


# ── Quick Actions ──────────────────────────────────────────────────────────

@router.get("/quick-actions")
async def list_quick_actions():
    """List quick actions."""
    return {"actions": portal_service.get_quick_actions()}


@router.post("/quick-actions/{action_id}/run")
async def run_quick_action(action_id: str, confirm: bool = False):
    """Run a quick action."""
    actions = {a["action_id"]: a for a in portal_service.get_quick_actions()}
    action = actions.get(action_id)
    if not action:
        raise HTTPException(status_code=404, detail="Action not found")

    if action.get("requires_confirmation") and not confirm:
        raise HTTPException(status_code=400, detail="This action requires confirmation. Set confirm=true.")

    # Execute action
    if action["action_type"] == "navigate":
        return {"status": "success", "action": action, "message": f"Navigate to {action.get('path', '')}"}
    elif action["action_type"] == "api":
        # For API actions, return instructions
        return {"status": "ready", "action": action, "message": f"Call {action.get('api_endpoint', '')}"}

    return {"status": "unknown", "message": "Unknown action type"}


# ── Runs ───────────────────────────────────────────────────────────────────

@router.get("/runs")
async def list_runs(module: str = None, status: str = None, query: str = None, limit: int = 50):
    """List runs from all modules."""
    filters = {}
    if module:
        filters["module"] = module
    if status:
        filters["status"] = status
    if query:
        filters["query"] = query
    runs = portal_service.list_runs(filters)
    return {"runs": runs[:limit], "total": len(runs)}


@router.get("/runs/{run_id}")
async def get_run(run_id: str):
    """Get run detail."""
    run = portal_service.get_run_detail(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


# ── Reports ────────────────────────────────────────────────────────────────

@router.get("/reports")
async def list_reports(report_type: str = None, module: str = None, limit: int = 50):
    """List reports."""
    filters = {}
    if report_type:
        filters["report_type"] = report_type
    if module:
        filters["module"] = module
    reports = portal_service.list_reports(filters)
    return {"reports": reports[:limit], "total": len(reports)}


@router.get("/reports/{report_id}")
async def get_report(report_id: str):
    """Get report detail."""
    report = portal_service.get_report_detail(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


# ── Notifications ──────────────────────────────────────────────────────────

@router.get("/notifications")
async def list_notifications():
    """List notifications."""
    dashboard = portal_service.get_dashboard()
    notifications = dashboard.get("notifications", [])
    unread = len([n for n in notifications if not n.get("read")])
    return {"notifications": notifications, "total": len(notifications), "unread_count": unread}


# ── Settings ───────────────────────────────────────────────────────────────

@router.get("/settings")
async def get_settings():
    """Get portal settings."""
    return portal_service.get_settings()


@router.patch("/settings")
async def update_settings(request: PortalSettingsUpdate):
    """Update portal settings."""
    return portal_service.update_settings(request.model_dump(exclude_unset=True))


# ── Demo ───────────────────────────────────────────────────────────────────

@router.get("/demo/status")
async def get_demo_status():
    """Get demo status."""
    return portal_service.get_demo_status()


@router.post("/demo/setup")
async def setup_demo():
    """Setup demo data."""
    return portal_service.setup_demo()


@router.post("/demo/run-sample-pipeline")
async def run_sample_pipeline():
    """Run sample pipeline."""
    return portal_service.run_sample_pipeline()


# ── Help ───────────────────────────────────────────────────────────────────

@router.get("/help")
async def list_help_docs():
    """List help documentation."""
    return {"docs": portal_service.list_help_docs()}


@router.get("/help/{doc_id}")
async def get_help_doc(doc_id: str):
    """Get help document."""
    doc = portal_service.get_help_doc(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc
