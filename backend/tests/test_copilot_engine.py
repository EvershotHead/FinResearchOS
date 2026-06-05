"""Tests for Copilot Engine."""
import pytest
from app.services.ai.copilot_engine import CopilotEngine
from app.services.ai.intent_router import IntentRouter
from app.services.ai.conversation_store import ConversationStore


class TestIntentRouter:
    """Test IntentRouter functionality."""

    def setup_method(self):
        self.router = IntentRouter()

    def test_backtest_intent(self):
        """Test backtest question intent."""
        result = self.router.classify_intent("解释一下最近的回测结果")
        assert result["intent"] == "backtest_question"
        assert "backtest_result" in result["tools"]

    def test_factor_intent(self):
        """Test factor question intent."""
        result = self.router.classify_intent("ICIR 是什么意思？")
        assert result["intent"] == "factor_question"
        assert "factor_result" in result["tools"]

    def test_portfolio_intent(self):
        """Test portfolio question intent."""
        result = self.router.classify_intent("分析组合风险")
        assert result["intent"] == "portfolio_question"

    def test_macro_intent(self):
        """Test macro question intent."""
        result = self.router.classify_intent("当前宏观周期是什么？")
        assert result["intent"] == "macro_question"

    def test_methodology_intent(self):
        """Test methodology question intent."""
        result = self.router.classify_intent("什么是 ICIR？请解释它的定义和含义")
        assert result["intent"] == "methodology_question"

    def test_cross_module_diagnosis(self):
        """Test cross-module diagnosis intent."""
        result = self.router.classify_intent("结合宏观状态，分析当前组合有什么风险")
        assert result["intent"] == "cross_module_diagnosis"
        assert len(result["tools"]) >= 2

    def test_general_chat(self):
        """Test general chat intent."""
        result = self.router.classify_intent("你好")
        assert result["intent"] == "general_chat"
        assert result["tools"] == []

    def test_select_tools(self):
        """Test tool selection."""
        available = ["backtest_result", "factor_result", "methodology_lookup"]
        tools = self.router.select_tools("解释回测结果", available)
        assert "backtest_result" in tools


class TestConversationStore:
    """Test ConversationStore functionality."""

    def setup_method(self):
        self.store = ConversationStore(store_dir="/tmp/test_copilot_store")

    def test_create_conversation(self):
        """Test creating a conversation."""
        conv = self.store.create_conversation("Test Title")
        assert conv["title"] == "Test Title"
        assert "conversation_id" in conv

    def test_get_conversation(self):
        """Test getting a conversation."""
        conv = self.store.create_conversation("Test")
        loaded = self.store.get_conversation(conv["conversation_id"])
        assert loaded is not None
        assert loaded["title"] == "Test"

    def test_list_conversations(self):
        """Test listing conversations."""
        self.store.create_conversation("Conv 1")
        self.store.create_conversation("Conv 2")
        convs = self.store.list_conversations()
        assert len(convs) >= 2

    def test_add_message(self):
        """Test adding a message."""
        conv = self.store.create_conversation("Test")
        msg = self.store.add_message(
            conv["conversation_id"], "user", "Hello"
        )
        assert msg["role"] == "user"
        assert msg["content"] == "Hello"

    def test_get_messages(self):
        """Test getting messages."""
        conv = self.store.create_conversation("Test")
        self.store.add_message(conv["conversation_id"], "user", "Hello")
        self.store.add_message(conv["conversation_id"], "assistant", "Hi!")

        messages = self.store.get_messages(conv["conversation_id"])
        assert len(messages) == 2

    def test_delete_conversation(self):
        """Test deleting a conversation."""
        conv = self.store.create_conversation("Test")
        assert self.store.delete_conversation(conv["conversation_id"]) is True
        assert self.store.get_conversation(conv["conversation_id"]) is None

    def test_rename_conversation(self):
        """Test renaming a conversation."""
        conv = self.store.create_conversation("Old Name")
        assert self.store.rename_conversation(conv["conversation_id"], "New Name") is True
        loaded = self.store.get_conversation(conv["conversation_id"])
        assert loaded["title"] == "New Name"


class TestCopilotEngine:
    """Test CopilotEngine functionality."""

    def setup_method(self):
        self.engine = CopilotEngine()

    def test_chat_basic(self):
        """Test basic chat."""
        response = self.engine.chat({
            "message": "你好",
            "provider": "mock",
            "use_tools": False,
            "use_rag": False,
        })
        assert "answer" in response
        assert len(response["answer"]) > 0
        assert response["provider"] == "mock"

    def test_chat_with_tools(self):
        """Test chat with tools enabled."""
        response = self.engine.chat({
            "message": "解释最近的回测结果",
            "provider": "mock",
            "use_tools": True,
            "use_rag": False,
        })
        assert "answer" in response
        assert "intent" in response

    def test_chat_creates_conversation(self):
        """Test that chat creates a conversation."""
        response = self.engine.chat({
            "message": "Test message",
            "provider": "mock",
        })
        assert "conversation_id" in response
        assert response["conversation_id"].startswith("conv_")

    def test_chat_returns_warnings(self):
        """Test that chat returns warnings."""
        response = self.engine.chat({
            "message": "分析回测",
            "provider": "mock",
        })
        assert "warnings" in response
        assert len(response["warnings"]) > 0

    def test_reindex_rag(self):
        """Test RAG reindexing."""
        result = self.engine.reindex_rag()
        assert result["status"] == "success"

    def test_search_rag(self):
        """Test RAG search."""
        # First index
        self.engine.reindex_rag()
        # Then search
        results = self.engine.search_rag("Sharpe Ratio")
        assert isinstance(results, list)
