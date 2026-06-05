"""Portal & System Integration Pydantic schemas."""
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────────

class ModuleCategory(str, Enum):
    research = "Research"
    strategy = "Strategy & Portfolio"
    productivity = "Productivity"
    automation = "Automation & Operations"
    data = "Data"


class SearchResultType(str, Enum):
    module = "module"
    run = "run"
    report = "report"
    workspace_project = "workspace_project"
    automation_task = "automation_task"
    automation_run = "automation_run"
    ai_conversation = "ai_conversation"
    note = "note"
    dataset = "dataset"
    doc = "doc"
    setting = "setting"


class ActivityType(str, Enum):
    run_created = "run_created"
    report_generated = "report_generated"
    project_updated = "project_updated"
    automation_failed = "automation_failed"
    automation_succeeded = "automation_succeeded"
    ai_conversation_updated = "ai_conversation_updated"
    backup_created = "backup_created"
    error_detected = "error_detected"
    data_quality_warning = "data_quality_warning"


# ── Module Models ──────────────────────────────────────────────────────────

class ModuleInfo(BaseModel):
    module_id: str
    name: str
    display_name: str
    description: str
    path: str
    category: str = "Research"
    status: str = "available"
    icon: Optional[str] = None
    tags: list[str] = []
    quick_actions: list[dict] = []
    docs_path: Optional[str] = None


class QuickAction(BaseModel):
    action_id: str
    label: str
    description: Optional[str] = None
    module: str
    action_type: str = "navigate"
    path: Optional[str] = None
    api_endpoint: Optional[str] = None
    payload: dict = {}
    requires_confirmation: bool = False
    risk_level: str = "low"


# ── Search Models ──────────────────────────────────────────────────────────

class GlobalSearchResult(BaseModel):
    result_id: str
    result_type: str
    title: str
    description: Optional[str] = None
    module: Optional[str] = None
    path: Optional[str] = None
    score: float = 0.0
    created_at: Optional[datetime] = None
    metadata: dict = {}


# ── Run Models ─────────────────────────────────────────────────────────────

class GlobalRunSummary(BaseModel):
    run_id: str
    module: str
    run_type: str
    title: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    summary: dict = {}
    report_id: Optional[str] = None
    workspace_project_id: Optional[str] = None
    path: Optional[str] = None
    warnings: list[str] = []


# ── Report Models ──────────────────────────────────────────────────────────

class GlobalReportSummary(BaseModel):
    report_id: str
    report_type: str
    title: str
    module: Optional[str] = None
    source_run_id: Optional[str] = None
    workspace_project_id: Optional[str] = None
    created_at: datetime
    format: str = "markdown"
    preview: Optional[str] = None
    path: Optional[str] = None
    tags: list[str] = []


# ── Activity Models ────────────────────────────────────────────────────────

class GlobalActivity(BaseModel):
    activity_id: str
    activity_type: str
    title: str
    description: Optional[str] = None
    module: Optional[str] = None
    related_id: Optional[str] = None
    path: Optional[str] = None
    created_at: datetime
    metadata: dict = {}


# ── Notification Models ────────────────────────────────────────────────────

class GlobalNotification(BaseModel):
    notification_id: str
    level: str = "info"
    title: str
    message: str
    source_module: Optional[str] = None
    related_id: Optional[str] = None
    path: Optional[str] = None
    read: bool = False
    created_at: datetime
    metadata: dict = {}


# ── Settings Models ────────────────────────────────────────────────────────

class PortalSettings(BaseModel):
    theme: str = "system"
    density: str = "comfortable"
    default_landing_page: str = "portal"
    show_status_bar: bool = True
    demo_mode_enabled: bool = True
    default_ai_provider: str = "mock"
    default_timezone: str = "Asia/Shanghai"


class PortalSettingsUpdate(BaseModel):
    theme: Optional[str] = None
    density: Optional[str] = None
    default_landing_page: Optional[str] = None
    show_status_bar: Optional[bool] = None
    demo_mode_enabled: Optional[bool] = None
    default_ai_provider: Optional[str] = None
    default_timezone: Optional[str] = None


# ── Dashboard Models ───────────────────────────────────────────────────────

class PortalDashboardResponse(BaseModel):
    system_status: dict = {}
    modules: list[ModuleInfo] = []
    recent_runs: list[GlobalRunSummary] = []
    recent_reports: list[GlobalReportSummary] = []
    recent_projects: list[dict] = []
    recent_activity: list[GlobalActivity] = []
    notifications: list[GlobalNotification] = []
    quick_actions: list[QuickAction] = []
    metrics_summary: dict = {}
    warnings: list[str] = []


# ── Demo Models ────────────────────────────────────────────────────────────

class DemoStatus(BaseModel):
    demo_ready: bool = False
    sample_data_exists: bool = False
    workspace_project_exists: bool = False
    recent_runs_count: int = 0
    recent_reports_count: int = 0
    warnings: list[str] = []


# ── Help Models ────────────────────────────────────────────────────────────

class HelpDoc(BaseModel):
    doc_id: str
    title: str
    description: str
    path: str
    category: str = "General"
    tags: list[str] = []


# ── Response Models ────────────────────────────────────────────────────────

class GlobalSearchResponse(BaseModel):
    query: str
    results: list[GlobalSearchResult] = []
    total: int = 0


class GlobalRunListResponse(BaseModel):
    runs: list[GlobalRunSummary] = []
    total: int = 0


class GlobalReportListResponse(BaseModel):
    reports: list[GlobalReportSummary] = []
    total: int = 0


class GlobalActivityListResponse(BaseModel):
    activities: list[GlobalActivity] = []
    total: int = 0


class GlobalNotificationListResponse(BaseModel):
    notifications: list[GlobalNotification] = []
    total: int = 0
    unread_count: int = 0


class QuickActionListResponse(BaseModel):
    actions: list[QuickAction] = []


class NavigationTree(BaseModel):
    groups: list[dict] = []
