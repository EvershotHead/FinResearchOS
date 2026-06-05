"""AICopilot Pydantic schemas."""
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────────

class AIProviderName(str, Enum):
    mock = "mock"
    openai_compatible = "openai_compatible"
    claude_compatible = "claude_compatible"
    local_compatible = "local_compatible"


class CopilotIntent(str, Enum):
    general_chat = "general_chat"
    methodology_question = "methodology_question"
    asset_analysis_question = "asset_analysis_question"
    factor_question = "factor_question"
    event_question = "event_question"
    macro_question = "macro_question"
    portfolio_question = "portfolio_question"
    backtest_question = "backtest_question"
    report_generation = "report_generation"
    data_summary = "data_summary"
    cross_module_diagnosis = "cross_module_diagnosis"
    unknown = "unknown"


class MessageRole(str, Enum):
    user = "user"
    assistant = "assistant"
    tool = "tool"
    system = "system"


# ── Provider Models ────────────────────────────────────────────────────────

class ProviderInfo(BaseModel):
    name: str
    display_name: str
    available: bool = True
    requires_api_key: bool = False
    configured: bool = False


class ProviderTestRequest(BaseModel):
    provider: AIProviderName = AIProviderName.mock


class ProviderTestResult(BaseModel):
    provider: str
    status: str  # "success" or "error"
    latency_ms: int = 0
    message: str = ""


class LLMResponse(BaseModel):
    provider: str
    model: str
    content: str
    tool_calls: list[dict] = []
    usage: dict = {}
    finish_reason: str = "stop"


# ── Tool Models ────────────────────────────────────────────────────────────

class ToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: dict = {}


class ToolResult(BaseModel):
    tool_name: str
    status: str  # "success" or "error"
    summary: dict = {}
    data: dict = {}
    citations: list[dict] = []
    warnings: list[str] = []
    display_type: str = "text"  # "table", "chart", "text"


class ToolRunRequest(BaseModel):
    tool_name: str
    tool_input: dict = {}


class ToolCallTrace(BaseModel):
    tool_name: str
    status: str
    summary: dict = {}
    latency_ms: Optional[int] = None
    error_message: Optional[str] = None


# ── RAG Models ─────────────────────────────────────────────────────────────

class DocumentChunk(BaseModel):
    chunk_id: str
    document_id: str
    content: str
    metadata: dict = {}
    score: Optional[float] = None


class RAGMatch(BaseModel):
    source: str
    section: Optional[str] = None
    content: str
    content_preview: Optional[str] = None
    score: Optional[float] = None


class RAGSearchRequest(BaseModel):
    query: str
    top_k: int = 5


class RAGSearchResponse(BaseModel):
    matches: list[RAGMatch] = []


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    n_chunks: int = 0
    warnings: list[str] = []


class RAGReindexResponse(BaseModel):
    status: str
    n_documents: int = 0
    n_chunks: int = 0
    warnings: list[str] = []


# ── Conversation Models ────────────────────────────────────────────────────

class ConversationCreate(BaseModel):
    title: str = "New Conversation"


class ConversationInfo(BaseModel):
    conversation_id: str
    title: str
    created_at: str
    updated_at: str
    last_message_preview: Optional[str] = None
    message_count: int = 0


class ConversationList(BaseModel):
    conversations: list[ConversationInfo] = []


class MessageCreate(BaseModel):
    role: MessageRole
    content: str
    provider: Optional[str] = None
    model: Optional[str] = None
    tool_call_json: Optional[dict] = None
    citation_json: Optional[list[dict]] = None


class MessageInfo(BaseModel):
    message_id: str
    conversation_id: str
    role: str
    content: str
    provider: Optional[str] = None
    model: Optional[str] = None
    tool_calls: list[dict] = []
    citations: list[dict] = []
    created_at: str


class MessageList(BaseModel):
    conversation_id: str
    messages: list[MessageInfo] = []


# ── Chat Models ────────────────────────────────────────────────────────────

class CopilotContext(BaseModel):
    active_module: Optional[str] = None
    active_run_id: Optional[str] = None


class Citation(BaseModel):
    source: str
    section: Optional[str] = None
    content_preview: Optional[str] = None
    score: Optional[float] = None


class SuggestedAction(BaseModel):
    label: str
    action: str
    payload: dict = {}


class CopilotChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str
    provider: AIProviderName = AIProviderName.mock
    model: Optional[str] = None
    use_tools: bool = True
    use_rag: bool = True
    context: CopilotContext = Field(default_factory=CopilotContext)


class CopilotChatResponse(BaseModel):
    conversation_id: str
    message_id: str
    answer: str
    provider: str
    model: str
    intent: str
    tool_calls: list[ToolCallTrace] = []
    citations: list[Citation] = []
    suggested_actions: list[SuggestedAction] = []
    warnings: list[str] = []


# ── Settings Models ────────────────────────────────────────────────────────

class AISettings(BaseModel):
    default_provider: str = "mock"
    default_model: str = "mock-finance-research"
    temperature: float = 0.2
    max_tokens: int = 2000
    rag_enabled: bool = True
    tool_calling_enabled: bool = True


class AISettingsUpdate(BaseModel):
    default_provider: Optional[str] = None
    default_model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    rag_enabled: Optional[bool] = None
    tool_calling_enabled: Optional[bool] = None


# ── Research Memo Models ───────────────────────────────────────────────────

class ResearchMemoRequest(BaseModel):
    topic: str
    include_runs: dict = {}
    format: str = "markdown"


class ResearchMemoResponse(BaseModel):
    memo_id: str
    title: str
    content: str
    format: str = "markdown"
    warnings: list[str] = []
