"""Copilot Engine - main orchestrator for AICopilot."""
import time
import uuid
from datetime import datetime
from typing import Any

from .providers.registry import LLMProviderRegistry, provider_registry
from .tools.registry import AIToolRegistry, tool_registry, register_all_tools
from .rag.retriever import RAGRetriever
from .rag.citation_builder import CitationBuilder
from .intent_router import IntentRouter
from .conversation_store import ConversationStore
from .safety import AISafetyService, safety_service
from .result_summarizer import ResultSummarizer, result_summarizer
from .prompts.system_prompts import get_system_prompt


class CopilotEngine:
    """Main orchestrator for AICopilot functionality."""

    def __init__(self):
        self.provider_registry = provider_registry
        self.tool_registry = tool_registry
        self.rag_retriever = RAGRetriever()
        self.citation_builder = CitationBuilder()
        self.intent_router = IntentRouter()
        self.conversation_store = ConversationStore()
        self.safety_service = safety_service
        self.result_summarizer = result_summarizer

        # Register all tools
        register_all_tools()

        # Try to load existing RAG index
        self.rag_retriever.load_index()

    def chat(self, request: dict) -> dict:
        """Process a chat request.

        Args:
            request: Chat request dict with message, provider, etc.

        Returns:
            Chat response dict.
        """
        start_time = time.time()

        message = request.get("message", "")
        provider_name = request.get("provider", "mock")
        model = request.get("model")
        use_tools = request.get("use_tools", True)
        use_rag = request.get("use_rag", True)
        context = request.get("context", {})
        conversation_id = request.get("conversation_id")

        # Create or get conversation
        if not conversation_id:
            conv = self.conversation_store.create_conversation(
                title=message[:50] + ("..." if len(message) > 50 else "")
            )
            conversation_id = conv["conversation_id"]

        # Save user message
        self.conversation_store.add_message(
            conversation_id=conversation_id,
            role="user",
            content=message,
        )

        # Classify intent
        intent_result = self.intent_router.classify_intent(message)
        intent = intent_result.get("intent", "general_chat")
        selected_tools = intent_result.get("tools", [])

        # Run tools if enabled
        tool_results = []
        tool_traces = []
        if use_tools and selected_tools:
            tool_results, tool_traces = self._run_tools(
                selected_tools, context, conversation_id
            )

        # RAG retrieval if enabled
        rag_context = ""
        citations = []
        if use_rag:
            rag_matches = self.rag_retriever.search(message, top_k=3)
            if rag_matches:
                rag_context = "\n\n".join([
                    f"[{m.get('source', '')}] {m.get('content', '')[:300]}"
                    for m in rag_matches
                ])
                citations = self.citation_builder.build_citations(rag_matches)

        # Get provider
        try:
            provider = self.provider_registry.get_provider(provider_name)
        except ValueError:
            provider = self.provider_registry.get_provider("mock")
            provider_name = "mock"

        # Build messages for LLM
        messages = self._build_messages(
            message=message,
            tool_results=tool_results,
            rag_context=rag_context,
            conversation_id=conversation_id,
        )

        # Call LLM
        try:
            llm_response = provider.chat(messages)
            answer = llm_response.get("content", "")
        except Exception as e:
            answer = f"AI Provider 调用失败: {str(e)}\n\n已切换到 MockProvider。"
            try:
                provider = self.provider_registry.get_provider("mock")
                llm_response = provider.chat(messages)
                answer = llm_response.get("content", "")
                provider_name = "mock"
            except Exception:
                pass

        # Apply safety filter
        answer = self.safety_service.filter_output(answer)

        # Generate suggested actions
        suggested_actions = self._generate_suggested_actions(intent, tool_results)

        # Save assistant message
        self.conversation_store.add_message(
            conversation_id=conversation_id,
            role="assistant",
            content=answer,
            provider=provider_name,
            model=llm_response.get("model", ""),
            tool_calls=[t.get("summary", {}) for t in tool_traces],
            citations=[{"source": c.get("source", ""), "section": c.get("section", "")} for c in citations],
        )

        # Calculate latency
        latency_ms = int((time.time() - start_time) * 1000)

        return {
            "conversation_id": conversation_id,
            "message_id": f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}",
            "answer": answer,
            "provider": provider_name,
            "model": llm_response.get("model", ""),
            "intent": intent,
            "tool_calls": tool_traces,
            "citations": citations,
            "suggested_actions": suggested_actions,
            "warnings": ["本回答仅用于金融研究、学习和模型解释，不构成任何投资建议。"],
        }

    def _run_tools(
        self, tool_names: list[str], context: dict, conversation_id: str
    ) -> tuple[list[dict], list[dict]]:
        """Run selected tools.

        Args:
            tool_names: List of tool names to run.
            context: Context dict.
            conversation_id: Conversation ID.

        Returns:
            Tuple of (tool_results, tool_traces).
        """
        tool_results = []
        tool_traces = []

        for tool_name in tool_names:
            start_time = time.time()

            try:
                # Prepare tool input from context
                tool_input = self._prepare_tool_input(tool_name, context)

                # Safety check
                is_safe, warning = self.safety_service.check_tool_safety(tool_name, tool_input)
                if not is_safe:
                    tool_traces.append({
                        "tool_name": tool_name,
                        "status": "blocked",
                        "summary": {"warning": warning},
                        "latency_ms": 0,
                        "error_message": warning,
                    })
                    continue

                # Run tool
                result = self.tool_registry.run_tool(tool_name, tool_input)
                latency_ms = int((time.time() - start_time) * 1000)

                tool_results.append(result)
                tool_traces.append({
                    "tool_name": tool_name,
                    "status": result.get("status", "unknown"),
                    "summary": result.get("summary", {}),
                    "latency_ms": latency_ms,
                })

                # Save tool call
                self.conversation_store.add_tool_call(
                    conversation_id=conversation_id,
                    message_id="",
                    tool_name=tool_name,
                    tool_input=tool_input,
                    tool_output_summary=result.get("summary", {}),
                    status=result.get("status", "unknown"),
                    latency_ms=latency_ms,
                )

            except Exception as e:
                latency_ms = int((time.time() - start_time) * 1000)
                tool_traces.append({
                    "tool_name": tool_name,
                    "status": "error",
                    "summary": {"error": str(e)},
                    "latency_ms": latency_ms,
                    "error_message": str(e),
                })

        return tool_results, tool_traces

    def _prepare_tool_input(self, tool_name: str, context: dict) -> dict:
        """Prepare tool input from context.

        Args:
            tool_name: Tool name.
            context: Context dict.

        Returns:
            Tool input dict.
        """
        tool_input = {}

        # Use active_run_id from context if available
        active_run_id = context.get("active_run_id")
        if active_run_id:
            tool_input["run_id"] = active_run_id

        # Tool-specific defaults
        if tool_name == "data_summary":
            tool_input.setdefault("query_type", "sample_data")
        elif tool_name == "methodology_lookup":
            tool_input.setdefault("query", "系统使用说明")
        elif tool_name == "sql_readonly":
            tool_input.setdefault("query", "SELECT 1")

        return tool_input

    def _build_messages(
        self, message: str, tool_results: list[dict],
        rag_context: str, conversation_id: str
    ) -> list[dict]:
        """Build messages for LLM call.

        Args:
            message: User message.
            tool_results: Tool execution results.
            rag_context: RAG context.
            conversation_id: Conversation ID.

        Returns:
            List of message dicts.
        """
        messages = []

        # System prompt
        tool_results_text = ""
        if tool_results:
            tool_results_text = self.result_summarizer.summarize_multiple_results(tool_results)

        system_prompt = get_system_prompt(
            rag_context=rag_context,
            tool_results=tool_results_text,
        )
        messages.append({"role": "system", "content": system_prompt})

        # Conversation history (last 10 messages)
        history = self.conversation_store.get_messages(conversation_id, limit=20)
        for msg in history[-10:]:  # Last 10 messages
            if msg.get("role") in ("user", "assistant"):
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"],
                })

        # Current user message
        messages.append({"role": "user", "content": message})

        return messages

    def _generate_suggested_actions(self, intent: str, tool_results: list[dict]) -> list[dict]:
        """Generate suggested actions based on intent and results.

        Args:
            intent: Classified intent.
            tool_results: Tool execution results.

        Returns:
            List of suggested action dicts.
        """
        actions = []

        if intent == "backtest_question":
            actions.append({
                "label": "生成回测报告",
                "action": "generate_report",
                "payload": {"report_type": "backtest"},
            })
            actions.append({
                "label": "打开 BacktestLab",
                "action": "navigate",
                "payload": {"path": "/backtestlab"},
            })

        elif intent == "factor_question":
            actions.append({
                "label": "生成因子报告",
                "action": "generate_report",
                "payload": {"report_type": "factor"},
            })

        elif intent == "portfolio_question":
            actions.append({
                "label": "生成组合报告",
                "action": "generate_report",
                "payload": {"report_type": "portfolio"},
            })

        elif intent == "macro_question":
            actions.append({
                "label": "生成宏观报告",
                "action": "generate_report",
                "payload": {"report_type": "macro"},
            })

        elif intent == "methodology_question":
            actions.append({
                "label": "查看完整文档",
                "action": "navigate",
                "payload": {"path": "/docs/model_methodology.md"},
            })

        # Add rebuild index action if RAG seems empty
        rag_stats = self.rag_retriever.get_stats()
        if rag_stats.get("n_chunks", 0) == 0:
            actions.append({
                "label": "重建知识库索引",
                "action": "reindex_rag",
                "payload": {},
            })

        return actions

    def reindex_rag(self) -> dict:
        """Rebuild RAG index.

        Returns:
            Indexing result dict.
        """
        return self.rag_retriever.index_docs()

    def search_rag(self, query: str, top_k: int = 5) -> list[dict]:
        """Search RAG knowledge base.

        Args:
            query: Search query.
            top_k: Number of results.

        Returns:
            List of search results.
        """
        return self.rag_retriever.search(query, top_k)

    def add_document(self, filepath: str) -> dict:
        """Add a document to RAG index.

        Args:
            filepath: Path to document.

        Returns:
            Document indexing result.
        """
        return self.rag_retriever.add_document(filepath)


# Global engine instance
copilot_engine = CopilotEngine()
