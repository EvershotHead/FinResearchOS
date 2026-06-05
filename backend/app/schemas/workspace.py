"""Research Workspace Pydantic schemas."""
from datetime import date, datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────────

class ProjectStatus(str, Enum):
    active = "active"
    paused = "paused"
    completed = "completed"
    archived = "archived"


class ProjectPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


class ProjectType(str, Enum):
    asset_research = "asset_research"
    factor_research = "factor_research"
    event_study = "event_study"
    macro_research = "macro_research"
    portfolio_research = "portfolio_research"
    backtest_research = "backtest_research"
    multi_module_research = "multi_module_research"
    academic_project = "academic_project"
    custom = "custom"


class ProjectItemType(str, Enum):
    dataset = "dataset"
    asset_run = "asset_run"
    factor_run = "factor_run"
    event_run = "event_run"
    macro_run = "macro_run"
    portfolio_run = "portfolio_run"
    backtest_run = "backtest_run"
    report = "report"
    ai_conversation = "ai_conversation"
    note = "note"
    task = "task"
    hypothesis = "hypothesis"
    attachment = "attachment"
    export = "export"


class TaskStatus(str, Enum):
    todo = "todo"
    doing = "doing"
    done = "done"
    blocked = "blocked"


class HypothesisStatus(str, Enum):
    untested = "untested"
    supported = "supported"
    rejected = "rejected"
    inconclusive = "inconclusive"


# ── Project Models ─────────────────────────────────────────────────────────

class ResearchProject(BaseModel):
    project_id: str
    title: str
    description: Optional[str] = None
    project_type: ProjectType = ProjectType.custom
    status: ProjectStatus = ProjectStatus.active
    priority: ProjectPriority = ProjectPriority.medium
    tags: list[str] = []
    owner: Optional[str] = None
    start_date: Optional[date] = None
    due_date: Optional[date] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    archived_at: Optional[datetime] = None
    metadata: dict = {}


class CreateProjectRequest(BaseModel):
    title: str
    description: Optional[str] = None
    project_type: ProjectType = ProjectType.custom
    priority: ProjectPriority = ProjectPriority.medium
    tags: list[str] = []
    owner: Optional[str] = None
    start_date: Optional[date] = None
    due_date: Optional[date] = None
    template_id: Optional[str] = None


class UpdateProjectRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    project_type: Optional[ProjectType] = None
    status: Optional[ProjectStatus] = None
    priority: Optional[ProjectPriority] = None
    tags: Optional[list[str]] = None
    owner: Optional[str] = None
    start_date: Optional[date] = None
    due_date: Optional[date] = None


# ── Project Item Models ────────────────────────────────────────────────────

class ProjectItem(BaseModel):
    item_id: str
    project_id: str
    item_type: ProjectItemType
    title: str
    description: Optional[str] = None
    source_module: Optional[str] = None
    source_id: Optional[str] = None
    source_run_id: Optional[str] = None
    source_report_id: Optional[str] = None
    source_conversation_id: Optional[str] = None
    tags: list[str] = []
    pinned: bool = False
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    metadata: dict = {}


class AddProjectItemRequest(BaseModel):
    item_type: ProjectItemType
    title: str
    description: Optional[str] = None
    source_module: Optional[str] = None
    source_id: Optional[str] = None
    source_run_id: Optional[str] = None
    source_report_id: Optional[str] = None
    source_conversation_id: Optional[str] = None
    tags: list[str] = []
    pinned: bool = False


class PinItemRequest(BaseModel):
    pinned: bool = True


# ── Note Models ────────────────────────────────────────────────────────────

class ResearchNote(BaseModel):
    note_id: str
    project_id: str
    title: str
    content_markdown: str = ""
    tags: list[str] = []
    linked_items: list[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class CreateNoteRequest(BaseModel):
    title: str
    content_markdown: str = ""
    tags: list[str] = []
    linked_items: list[str] = []


class UpdateNoteRequest(BaseModel):
    title: Optional[str] = None
    content_markdown: Optional[str] = None
    tags: Optional[list[str]] = None
    linked_items: Optional[list[str]] = None


# ── Task Models ────────────────────────────────────────────────────────────

class ResearchTask(BaseModel):
    task_id: str
    project_id: str
    title: str
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: ProjectPriority = ProjectPriority.medium
    due_date: Optional[date] = None
    linked_items: list[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class CreateTaskRequest(BaseModel):
    title: str
    description: Optional[str] = None
    priority: ProjectPriority = ProjectPriority.medium
    due_date: Optional[date] = None
    linked_items: list[str] = []


class UpdateTaskRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[ProjectPriority] = None
    due_date: Optional[date] = None
    linked_items: Optional[list[str]] = None


# ── Hypothesis Models ──────────────────────────────────────────────────────

class ResearchHypothesis(BaseModel):
    hypothesis_id: str
    project_id: str
    statement: str
    rationale: Optional[str] = None
    status: HypothesisStatus = HypothesisStatus.untested
    confidence: Optional[float] = None
    evidence_item_ids: list[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class CreateHypothesisRequest(BaseModel):
    statement: str
    rationale: Optional[str] = None
    status: HypothesisStatus = HypothesisStatus.untested
    confidence: Optional[float] = None
    evidence_item_ids: list[str] = []


class UpdateHypothesisRequest(BaseModel):
    statement: Optional[str] = None
    rationale: Optional[str] = None
    status: Optional[HypothesisStatus] = None
    confidence: Optional[float] = None


class LinkEvidenceRequest(BaseModel):
    item_ids: list[str]


# ── Dataset Models ─────────────────────────────────────────────────────────

class DatasetReference(BaseModel):
    dataset_id: str
    project_id: str
    name: str
    data_source: str
    data_type: str
    path_or_table: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    symbols: list[str] = []
    description: Optional[str] = None
    quality_summary: dict = {}
    created_at: datetime = Field(default_factory=datetime.now)
    metadata: dict = {}


class DatasetReferenceRequest(BaseModel):
    name: str
    data_source: str
    data_type: str
    path_or_table: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    symbols: list[str] = []
    description: Optional[str] = None


# ── Timeline Models ────────────────────────────────────────────────────────

class ProjectTimelineEvent(BaseModel):
    event_id: str
    project_id: str
    event_type: str
    title: str
    description: Optional[str] = None
    related_item_id: Optional[str] = None
    source_module: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    metadata: dict = {}


# ── Template Models ────────────────────────────────────────────────────────

class ProjectTemplate(BaseModel):
    template_id: str
    title: str
    description: str
    project_type: ProjectType
    default_tasks: list[dict] = []
    default_hypotheses: list[dict] = []
    recommended_modules: list[str] = []


class CreateFromTemplateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    tags: list[str] = []
    priority: ProjectPriority = ProjectPriority.medium


# ── Export Models ──────────────────────────────────────────────────────────

class ProjectExport(BaseModel):
    export_id: str
    project_id: str
    format: str
    content: Optional[str] = None
    file_path: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    metadata: dict = {}


class ExportRequest(BaseModel):
    format: str = "markdown"
    include_notes: bool = True
    include_reports: bool = True
    include_runs_summary: bool = True
    include_timeline: bool = True
    include_hypotheses: bool = True
    include_tasks: bool = True
    include_datasets: bool = True


# ── AI Context Models ──────────────────────────────────────────────────────

class WorkspaceAIContext(BaseModel):
    project_id: str
    context_summary: str = ""
    linked_runs: dict = {}
    notes_summary: str = ""
    hypotheses: list[dict] = []
    open_tasks: list[dict] = []
    reports: list[dict] = []
    warnings: list[str] = []


class ResearchMemoRequest(BaseModel):
    provider: str = "mock"
    memo_type: str = "summary"
    include_items: bool = True
    include_notes: bool = True
    include_hypotheses: bool = True
    format: str = "markdown"


class ResearchMemoResponse(BaseModel):
    memo_id: str
    title: str
    content: str
    created_at: datetime = Field(default_factory=datetime.now)
    warnings: list[str] = []


# ── Dashboard Models ───────────────────────────────────────────────────────

class WorkspaceDashboard(BaseModel):
    summary: dict = {}
    recent_projects: list[dict] = []
    recent_activity: list[dict] = []
    task_summary: dict = {}
    project_type_distribution: list[dict] = []


# ── Response Models ────────────────────────────────────────────────────────

class ProjectListResponse(BaseModel):
    projects: list[dict] = []
    total: int = 0


class ProjectDetailResponse(BaseModel):
    project: dict = {}
    items: list[dict] = []
    notes: list[dict] = []
    tasks: list[dict] = []
    hypotheses: list[dict] = []
    datasets: list[dict] = []
    timeline: list[dict] = []
    summary: dict = {}
