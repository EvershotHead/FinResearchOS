"""Operations & Observability Pydantic schemas."""
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────────

class ServiceStatus(str, Enum):
    healthy = "healthy"
    degraded = "degraded"
    unhealthy = "unhealthy"
    unknown = "unknown"


class MetricType(str, Enum):
    counter = "counter"
    gauge = "gauge"
    histogram = "histogram"


class LogLevel(str, Enum):
    debug = "DEBUG"
    info = "INFO"
    warning = "WARNING"
    error = "ERROR"
    critical = "CRITICAL"


class BackupType(str, Enum):
    database = "database"
    files = "files"
    config = "config"
    full = "full"


class BackupStatus(str, Enum):
    pending = "pending"
    running = "running"
    success = "success"
    failed = "failed"


# ── Health Models ──────────────────────────────────────────────────────────

class HealthCheckResult(BaseModel):
    service_name: str
    status: ServiceStatus = ServiceStatus.healthy
    latency_ms: Optional[int] = None
    message: Optional[str] = None
    details: dict = {}
    checked_at: datetime = Field(default_factory=datetime.now)


class SystemHealthResponse(BaseModel):
    status: ServiceStatus = ServiceStatus.healthy
    checked_at: datetime = Field(default_factory=datetime.now)
    uptime_seconds: Optional[int] = None
    version: Optional[str] = None
    environment: str = "development"
    services: list[HealthCheckResult] = []
    warnings: list[str] = []


# ── Metrics Models ─────────────────────────────────────────────────────────

class ApiRequestMetric(BaseModel):
    request_id: str
    method: str
    path: str
    status_code: int
    latency_ms: int
    user_id: Optional[str] = None
    client_ip_hash: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


class SystemMetric(BaseModel):
    metric_name: str
    metric_type: MetricType = MetricType.counter
    value: float = 0.0
    labels: dict = {}
    recorded_at: datetime = Field(default_factory=datetime.now)


class MetricsSummary(BaseModel):
    api: dict = {}
    automation: dict = {}
    data_quality: dict = {}
    ai: dict = {}
    reports: dict = {}
    analysis: dict = {}


# ── Log Models ─────────────────────────────────────────────────────────────

class LogEntry(BaseModel):
    log_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    level: str = "INFO"
    logger: str = "app"
    message: str
    request_id: Optional[str] = None
    module: Optional[str] = None
    user_id: Optional[str] = None
    context: dict = {}


class ErrorEvent(BaseModel):
    error_id: str
    request_id: Optional[str] = None
    error_type: str = "UNKNOWN"
    message: str
    module: Optional[str] = None
    path: Optional[str] = None
    severity: str = "error"
    stack_trace_available: bool = False
    created_at: datetime = Field(default_factory=datetime.now)
    metadata: dict = {}


# ── Audit Models ───────────────────────────────────────────────────────────

class AuditEvent(BaseModel):
    audit_id: str
    actor_user_id: Optional[str] = None
    actor_type: str = "system"
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    module: Optional[str] = None
    outcome: str = "success"
    request_id: Optional[str] = None
    ip_hash: Optional[str] = None
    metadata: dict = {}
    created_at: datetime = Field(default_factory=datetime.now)


# ── Backup Models ──────────────────────────────────────────────────────────

class BackupRecord(BaseModel):
    backup_id: str
    backup_type: BackupType = BackupType.config
    status: BackupStatus = BackupStatus.pending
    file_path: Optional[str] = None
    size_bytes: Optional[int] = None
    checksum: Optional[str] = None
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    metadata: dict = {}


class CreateBackupRequest(BaseModel):
    backup_type: BackupType = BackupType.config
    include_data: bool = False
    include_reports: bool = True
    include_workspace: bool = True


class BackupVerifyResult(BaseModel):
    backup_id: str
    valid: bool
    checksum_match: bool = True
    file_exists: bool = True
    message: str = ""


# ── Config Models ──────────────────────────────────────────────────────────

class ConfigItem(BaseModel):
    name: str
    configured: bool = False
    masked_value: Optional[str] = None
    required: bool = False
    warning: Optional[str] = None


class ConfigStatus(BaseModel):
    environment: str = "development"
    debug: bool = False
    single_user_mode: bool = True
    required: list[ConfigItem] = []
    optional: list[ConfigItem] = []
    warnings: list[str] = []


class ConfigSnapshot(BaseModel):
    snapshot_id: str
    environment: str
    config_summary: dict = {}
    secret_status: dict = {}
    created_at: datetime = Field(default_factory=datetime.now)


# ── Diagnostics Models ─────────────────────────────────────────────────────

class DiagnosticsRequest(BaseModel):
    include_logs: bool = True
    include_metrics: bool = True
    include_config: bool = True
    include_recent_errors: bool = True
    include_recent_automation_runs: bool = True
    include_data_quality: bool = True
    redact_secrets: bool = True


class DiagnosticsReport(BaseModel):
    diagnostic_id: str
    status: str = "success"
    summary: dict = {}
    content_markdown: str = ""
    file_path: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


# ── Response Models ────────────────────────────────────────────────────────

class LogListResponse(BaseModel):
    logs: list[dict] = []
    total: int = 0


class ErrorListResponse(BaseModel):
    errors: list[dict] = []
    total: int = 0


class AuditListResponse(BaseModel):
    events: list[dict] = []
    total: int = 0


class BackupListResponse(BaseModel):
    backups: list[dict] = []
    total: int = 0
