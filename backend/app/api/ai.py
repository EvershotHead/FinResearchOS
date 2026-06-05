"""AICopilot API router."""
import os
import shutil
import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException, UploadFile, File

from ..schemas.ai import (
    AIProviderName,
    CopilotChatRequest,
    CopilotChatResponse,
    ProviderInfo,
    ProviderTestRequest,
    ProviderTestResult,
    AISettings,
    AISettingsUpdate,
    ConversationCreate,
    ConversationInfo,
    ConversationList,
    MessageList,
    ToolDefinition,
    ToolRunRequest,
    RAGSearchRequest,
    RAGSearchResponse,
    RAGMatch,
    DocumentUploadResponse,
    RAGReindexResponse,
    ResearchMemoRequest,
    ResearchMemoResponse,
)
from ..services.ai.copilot_engine import copilot_engine

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])

# ── Provider Endpoints ─────────────────────────────────────────────────────

@router.get("/providers")
async def list_providers():
    """List available AI providers."""
    providers = copilot_engine.provider_registry.list_providers()
    return {"providers": providers}


@router.post("/providers/test")
async def test_provider(request: ProviderTestRequest):
    """Test an AI provider connection."""
    try:
        result = copilot_engine.provider_registry.test_provider(request.provider.value)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ── Settings Endpoints ────────────────────────────────────────────────────

# In-memory settings store
_ai_settings = AISettings()


@router.get("/settings")
async def get_settings():
    """Get AI settings."""
    return _ai_settings


@router.post("/settings")
async def update_settings(settings: AISettingsUpdate):
    """Update AI settings."""
    global _ai_settings
    update_data = settings.model_dump(exclude_unset=True)
    _ai_settings = _ai_settings.model_copy(update=update_data)
    return _ai_settings


# ── Conversation Endpoints ─────────────────────────────────────────────────

@router.post("/conversations")
async def create_conversation(request: ConversationCreate):
    """Create a new conversation."""
    conv = copilot_engine.conversation_store.create_conversation(request.title)
    return {
        "conversation_id": conv["conversation_id"],
        "title": conv["title"],
        "created_at": conv["created_at"],
    }


@router.get("/conversations")
async def list_conversations():
    """List all conversations."""
    conversations = copilot_engine.conversation_store.list_conversations()
    return {"conversations": conversations}


@router.get("/conversations/{conversation_id}/messages")
async def get_messages(conversation_id: str):
    """Get messages from a conversation."""
    messages = copilot_engine.conversation_store.get_messages(conversation_id)
    if not messages and not copilot_engine.conversation_store.get_conversation(conversation_id):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {
        "conversation_id": conversation_id,
        "messages": messages,
    }


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    success = copilot_engine.conversation_store.delete_conversation(conversation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"status": "deleted"}


# ── Chat Endpoint ──────────────────────────────────────────────────────────

@router.post("/chat")
async def chat(request: CopilotChatRequest):
    """Send a chat message to AICopilot."""
    try:
        response = copilot_engine.chat({
            "message": request.message,
            "provider": request.provider.value,
            "model": request.model,
            "use_tools": request.use_tools,
            "use_rag": request.use_rag,
            "context": request.context.model_dump(),
            "conversation_id": request.conversation_id,
        })
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Tool Endpoints ─────────────────────────────────────────────────────────

@router.get("/tools")
async def list_tools():
    """List available AI tools."""
    tools = copilot_engine.tool_registry.list_tools()
    return {"tools": tools}


@router.post("/tools/run")
async def run_tool(request: ToolRunRequest):
    """Manually run an AI tool."""
    try:
        result = copilot_engine.tool_registry.run_tool(
            request.tool_name, request.tool_input
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── RAG Endpoints ──────────────────────────────────────────────────────────

@router.post("/rag/reindex")
async def reindex_rag():
    """Rebuild RAG knowledge base index."""
    result = copilot_engine.reindex_rag()
    return result


@router.post("/rag/search")
async def search_rag(request: RAGSearchRequest):
    """Search RAG knowledge base."""
    matches = copilot_engine.search_rag(request.query, request.top_k)
    return {"matches": matches}


@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a document to the knowledge base."""
    # Validate file type
    allowed_extensions = [".md", ".txt", ".csv", ".pdf"]
    filename = file.filename or ""
    ext = os.path.splitext(filename)[1].lower()

    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Allowed: {allowed_extensions}"
        )

    # Save file
    upload_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "data", "copilot", "documents"
    )
    os.makedirs(upload_dir, exist_ok=True)

    document_id = f"doc_{uuid.uuid4().hex[:8]}"
    filepath = os.path.join(upload_dir, f"{document_id}{ext}")

    try:
        with open(filepath, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # Index the document
        result = copilot_engine.add_document(filepath)

        return {
            "document_id": result.get("document_id", document_id),
            "filename": filename,
            "status": "success",
            "n_chunks": result.get("n_chunks", 0),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Research Memo Endpoint ─────────────────────────────────────────────────

@router.post("/research-memo")
async def generate_research_memo(request: ResearchMemoRequest):
    """Generate a research memo."""
    try:
        # Collect context from runs
        context = {}
        include_runs = request.include_runs or {}

        # Gather data from various labs
        if include_runs.get("backtest_run_id"):
            from .backtest import backtest_runs
            run_id = include_runs["backtest_run_id"]
            if run_id in backtest_runs:
                context["backtest"] = backtest_runs[run_id].get("summary", {})

        if include_runs.get("portfolio_run_id"):
            from .portfolio import portfolio_runs
            run_id = include_runs["portfolio_run_id"]
            if run_id in portfolio_runs:
                context["portfolio"] = portfolio_runs[run_id].get("summary", {})

        if include_runs.get("macro_run_id"):
            from .macro import macro_runs
            run_id = include_runs["macro_run_id"]
            if run_id in macro_runs:
                context["macro"] = macro_runs[run_id].get("summary", {})

        # Generate memo using provider
        from ..services.ai.prompts.report_prompts import get_research_memo_prompt
        prompt = get_research_memo_prompt(request.topic, context)

        provider = copilot_engine.provider_registry.get_provider("mock")
        response = provider.chat([{"role": "user", "content": prompt}])

        memo_id = f"memo_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        return {
            "memo_id": memo_id,
            "title": request.topic,
            "content": response.get("content", ""),
            "format": request.format,
            "warnings": ["本研究备忘录仅供研究参考，不构成投资建议。"],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
