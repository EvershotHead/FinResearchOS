"""Operations & Observability API router."""
from datetime import datetime
from fastapi import APIRouter, HTTPException
from ..schemas.ops import (
    CreateBackupRequest, DiagnosticsRequest,
)
from ..services.ops.ops_service import ops_service

router = APIRouter(prefix="/api/v1/ops", tags=["operations"])


# ── Health ──────────────────────────────────────────────────────────────────

@router.get("/health")
async def health_check():
    """Comprehensive health check."""
    return ops_service.check_health()


@router.get("/liveness")
async def liveness():
    """Simple liveness check."""
    return ops_service.check_liveness()


@router.get("/readiness")
async def readiness():
    """Readiness check."""
    return ops_service.check_readiness()


# ── Metrics ─────────────────────────────────────────────────────────────────

@router.get("/metrics/summary")
async def metrics_summary():
    """Get metrics summary."""
    return ops_service.get_metrics_summary()


@router.get("/metrics/prometheus")
async def metrics_prometheus():
    """Prometheus-compatible metrics (basic text format)."""
    summary = ops_service.get_metrics_summary()
    lines = ["# FinResearchOS Metrics", ""]

    # API metrics
    for key, value in summary.get("api", {}).items():
        lines.append(f"finresearchos_api_{key} {value}")

    # Automation metrics
    for key, value in summary.get("automation", {}).items():
        lines.append(f"finresearchos_automation_{key} {value}")

    return "\n".join(lines)


# ── Logs ────────────────────────────────────────────────────────────────────

@router.get("/logs")
async def query_logs(level: str = None, module: str = None, request_id: str = None,
                     query: str = None, from_date: str = None, to_date: str = None,
                     limit: int = 100):
    """Query log entries."""
    return ops_service.query_logs(level=level, module=module, request_id=request_id,
                                  query=query, from_date=from_date, to_date=to_date,
                                  limit=min(limit, 1000))


@router.get("/errors")
async def query_errors(error_type: str = None, module: str = None,
                       from_date: str = None, limit: int = 100):
    """Query error events."""
    return ops_service.query_errors(error_type=error_type, module=module,
                                    from_date=from_date, limit=min(limit, 1000))


@router.get("/errors/{error_id}")
async def get_error(error_id: str):
    """Get error by ID."""
    error = ops_service.get_error(error_id)
    if not error:
        raise HTTPException(status_code=404, detail="Error not found")
    return error


# ── Audit ───────────────────────────────────────────────────────────────────

@router.get("/audit")
async def query_audit(action: str = None, module: str = None, actor_type: str = None,
                      outcome: str = None, from_date: str = None, limit: int = 100):
    """Query audit events."""
    return ops_service.query_audit(action=action, module=module, actor_type=actor_type,
                                   outcome=outcome, from_date=from_date,
                                   limit=min(limit, 1000))


# ── Config ──────────────────────────────────────────────────────────────────

@router.get("/config/status")
async def config_status():
    """Get configuration status."""
    return ops_service.get_config_status()


@router.get("/config/snapshot")
async def config_snapshot():
    """Create a config snapshot."""
    config = ops_service.get_config_status()
    return {
        "snapshot_id": ops_service._gen_id("snap"),
        "environment": config["environment"],
        "config_summary": config,
        "created_at": datetime.now().isoformat(),
    }


# ── Backups ─────────────────────────────────────────────────────────────────

@router.post("/backups")
async def create_backup(request: CreateBackupRequest = None):
    """Create a backup."""
    if request is None:
        request = CreateBackupRequest()
    result = ops_service.create_backup(
        backup_type=request.backup_type.value,
        include_data=request.include_data,
        include_reports=request.include_reports,
        include_workspace=request.include_workspace,
    )
    if result.get("status") == "failed":
        raise HTTPException(status_code=500, detail=result.get("error_message"))
    return result


@router.get("/backups")
async def list_backups():
    """List backups."""
    return {"backups": ops_service.list_backups(), "total": len(ops_service.list_backups())}


@router.get("/backups/{backup_id}")
async def get_backup(backup_id: str):
    """Get backup by ID."""
    backup = ops_service.get_backup(backup_id)
    if not backup:
        raise HTTPException(status_code=404, detail="Backup not found")
    return backup


@router.post("/backups/{backup_id}/verify")
async def verify_backup(backup_id: str):
    """Verify a backup."""
    return ops_service.verify_backup(backup_id)


# ── Diagnostics ─────────────────────────────────────────────────────────────

@router.post("/diagnostics")
async def generate_diagnostics(request: DiagnosticsRequest = None):
    """Generate a diagnostics report."""
    if request is None:
        request = DiagnosticsRequest()
    return ops_service.generate_diagnostics(request.model_dump())


# ── System Info ─────────────────────────────────────────────────────────────

@router.get("/system/info")
async def system_info():
    """Get system information."""
    return ops_service.get_system_info()
