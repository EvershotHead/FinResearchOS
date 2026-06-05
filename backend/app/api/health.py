"""Health check API"""
from fastapi import APIRouter
from datetime import datetime

router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "0.1.0",
        "service": "FinResearchOS"
    }


@router.get("/ready")
async def readiness_check():
    """Readiness check endpoint"""
    from ..core.database import db_manager
    from ..core.config import settings

    checks = {
        "database": False,
        "tushare": False,
    }

    # Check database
    try:
        conn = db_manager.get_connection()
        conn.execute("SELECT 1")
        checks["database"] = True
    except Exception:
        pass

    # Check Tushare
    checks["tushare"] = bool(settings.TUSHARE_TOKEN)

    return {
        "status": "ready" if checks["database"] else "not_ready",
        "checks": checks,
        "timestamp": datetime.now().isoformat()
    }
