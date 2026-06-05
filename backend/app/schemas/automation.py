"""Automation & Scheduler Pydantic schemas."""
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────────

class AutomationTaskStatus(str, Enum):
    enabled = "enabled"
    disabled = "disabled"
    paused = "paused"
    archived = "archived"


class AutomationRunStatus(str, Enum):
    pending = "pending"
    running = "running"
    success = "success"
    failed = "failed"
    cancelled = "cancelled"
    timeout = "timeout"
    skipped = "skipped"
    partial_success = "partial_success"


class AutomationTaskType(str, Enum):
    data_update = "data_update"
    data_quality_check = "data_quality_check"
    asset_analysis = "asset_analysis"
    factor_analysis = "factor_analysis"
    event_study = "event_study"
    macro_analysis = "macro_analysis"
    portfolio_analysis = "portfolio_analysis"
    backtest_run = "backtest_run"
    report_generation = "report_generation"
    ai_summary = "ai_summary"
    workspace_export = "workspace_export"
    research_pipeline = "research_pipeline"


class ScheduleType(str, Enum):
    manual = "manual"
    once = "once"
    interval = "interval"
    cron = "cron"


# ── Policy Models ──────────────────────────────────────────────────────────

class RetryPolicy(BaseModel):
    max_retries: int = 2
    retry_delay_seconds: int = 60
    exponential_backoff: bool = True
    max_retry_delay_seconds: int = 3600


class TimeoutPolicy(BaseModel):
    timeout_seconds: int = 1800


class NotificationConfig(BaseModel):
    on_success: bool = False
    on_failure: bool = True
    on_partial_success: bool = True
    channels: list[str] = ["in_app"]
    webhook_url: Optional[str] = None
    email_to: list[str] = []


# ── Schedule Models ────────────────────────────────────────────────────────

class ScheduleConfig(BaseModel):
    schedule_type: ScheduleType = ScheduleType.manual
    timezone: str = "Asia/Shanghai"
    run_at: Optional[datetime] = None
    interval_seconds: Optional[int] = None
    interval_minutes: Optional[int] = None
    interval_hours: Optional[int] = None
    interval_days: Optional[int] = None
    cron_expression: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


# ── Task Models ────────────────────────────────────────────────────────────

class AutomationTask(BaseModel):
    task_id: str
    name: str
    description: Optional[str] = None
    task_type: AutomationTaskType
    status: AutomationTaskStatus = AutomationTaskStatus.enabled
    schedule: ScheduleConfig = Field(default_factory=ScheduleConfig)
    config: dict = {}
    retry_policy: RetryPolicy = Field(default_factory=RetryPolicy)
    timeout_policy: TimeoutPolicy = Field(default_factory=TimeoutPolicy)
    notification_config: NotificationConfig = Field(default_factory=NotificationConfig)
    workspace_project_id: Optional[str] = None
    tags: list[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    last_run_at: Optional[datetime] = None
    next_run_at: Optional[datetime] = None
    metadata: dict = {}


class CreateTaskRequest(BaseModel):
    name: str
    description: Optional[str] = None
    task_type: AutomationTaskType
    status: AutomationTaskStatus = AutomationTaskStatus.enabled
    schedule: ScheduleConfig = Field(default_factory=ScheduleConfig)
    config: dict = {}
    retry_policy: RetryPolicy = Field(default_factory=RetryPolicy)
    timeout_policy: TimeoutPolicy = Field(default_factory=TimeoutPolicy)
    notification_config: NotificationConfig = Field(default_factory=NotificationConfig)
    workspace_project_id: Optional[str] = None
    tags: list[str] = []


class UpdateTaskRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[AutomationTaskStatus] = None
    schedule: Optional[ScheduleConfig] = None
    config: Optional[dict] = None
    retry_policy: Optional[RetryPolicy] = None
    timeout_policy: Optional[TimeoutPolicy] = None
    notification_config: Optional[NotificationConfig] = None
    workspace_project_id: Optional[str] = None
    tags: Optional[list[str]] = None


class RunTaskRequest(BaseModel):
    dry_run: bool = False
    override_config: dict = {}


# ── Run Models ─────────────────────────────────────────────────────────────

class AutomationRun(BaseModel):
    run_id: str
    task_id: str
    task_type: AutomationTaskType
    status: AutomationRunStatus
    triggered_by: str = "manual"
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_ms: Optional[int] = None
    attempt: int = 1
    result_summary: dict = {}
    output_refs: dict = {}
    error_message: Optional[str] = None
    logs: list[dict] = []
    created_at: datetime = Field(default_factory=datetime.now)


class AutomationLogEntry(BaseModel):
    timestamp: datetime
    level: str = "info"
    message: str
    context: dict = {}


# ── Workflow Models ────────────────────────────────────────────────────────

class WorkflowStep(BaseModel):
    step_id: str
    name: str
    task_type: AutomationTaskType
    config: dict = {}
    depends_on: list[str] = []
    continue_on_failure: bool = False
    output_key: Optional[str] = None


class ResearchWorkflow(BaseModel):
    workflow_id: str
    name: str
    description: Optional[str] = None
    steps: list[WorkflowStep] = []
    workspace_project_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class CreateWorkflowRequest(BaseModel):
    name: str
    description: Optional[str] = None
    steps: list[WorkflowStep] = []
    workspace_project_id: Optional[str] = None


class WorkflowRun(BaseModel):
    workflow_run_id: str
    workflow_id: str
    status: AutomationRunStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_ms: Optional[int] = None
    step_runs: list[dict] = []
    result_summary: dict = {}
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


# ── Notification Models ────────────────────────────────────────────────────

class AutomationNotification(BaseModel):
    notification_id: str
    task_id: Optional[str] = None
    run_id: Optional[str] = None
    level: str = "info"
    title: str
    message: str
    channel: str = "in_app"
    status: str = "unread"
    created_at: datetime = Field(default_factory=datetime.now)
    read_at: Optional[datetime] = None
    metadata: dict = {}


# ── Template Models ────────────────────────────────────────────────────────

class AutomationTemplate(BaseModel):
    template_id: str
    title: str
    description: str
    task_type: AutomationTaskType
    default_schedule: dict = {}
    default_config: dict = {}


class CreateFromTemplateRequest(BaseModel):
    name: str
    workspace_project_id: Optional[str] = None
    overrides: dict = {}


# ── Dashboard Models ───────────────────────────────────────────────────────

class AutomationDashboard(BaseModel):
    summary: dict = {}
    recent_runs: list[dict] = []
    upcoming_runs: list[dict] = []
    failed_runs: list[dict] = []
    notifications: list[dict] = []


# ── Response Models ────────────────────────────────────────────────────────

class TaskListResponse(BaseModel):
    tasks: list[dict] = []
    total: int = 0


class RunListResponse(BaseModel):
    runs: list[dict] = []
    total: int = 0


class NotificationListResponse(BaseModel):
    notifications: list[dict] = []
    total: int = 0
    unread_count: int = 0
