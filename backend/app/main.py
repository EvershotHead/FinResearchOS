"""FastAPI main application"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .api import health, data_sources, analysis, factors, events, macro, portfolio, backtest, ai, workspace, automation, ops, governance, portal


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: run startup and shutdown logic."""
    from pathlib import Path

    # Ensure data directories exist
    for dir_path in [settings.DATA_DIR, settings.SAMPLE_DATA_DIR,
                     settings.UPLOAD_DIR, settings.REPORT_OUTPUT_DIR]:
        Path(dir_path).mkdir(parents=True, exist_ok=True)

    # Initialize database
    from .core.database import db_manager
    db_manager.get_connection()

    # Warm up the CSV provider (loads any available sample data)
    from .providers import CSVProvider
    CSVProvider()

    yield

    # Shutdown: close the database connection
    db_manager.close()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Financial Research Operating System - Backend API",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware
from .middleware.request_context import RequestContextMiddleware
from .middleware.request_logging import RequestLoggingMiddleware
from .middleware.security_headers import SecurityHeadersMiddleware

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(RequestContextMiddleware)

# Include routers
app.include_router(health.router)
app.include_router(data_sources.router)
app.include_router(analysis.router)
app.include_router(factors.router)
app.include_router(events.router)
app.include_router(macro.router)
app.include_router(portfolio.router)
app.include_router(backtest.router)
app.include_router(ai.router)
app.include_router(workspace.router)
app.include_router(automation.router)
app.include_router(ops.router)
app.include_router(governance.router)
app.include_router(portal.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/health"
    }
