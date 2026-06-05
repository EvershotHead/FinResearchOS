"""Tests for AI API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestAIProviders:
    """Test AI provider endpoints."""

    def test_list_providers(self):
        """Test listing providers."""
        response = client.get("/api/v1/ai/providers")
        assert response.status_code == 200
        data = response.json()
        assert "providers" in data
        assert len(data["providers"]) >= 1

    def test_test_provider(self):
        """Test testing a provider."""
        response = client.post("/api/v1/ai/providers/test", json={
            "provider": "mock"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"


class TestAISettings:
    """Test AI settings endpoints."""

    def test_get_settings(self):
        """Test getting settings."""
        response = client.get("/api/v1/ai/settings")
        assert response.status_code == 200
        data = response.json()
        assert "default_provider" in data

    def test_update_settings(self):
        """Test updating settings."""
        response = client.post("/api/v1/ai/settings", json={
            "temperature": 0.5
        })
        assert response.status_code == 200


class TestAIConversations:
    """Test conversation endpoints."""

    def test_create_conversation(self):
        """Test creating a conversation."""
        response = client.post("/api/v1/ai/conversations", json={
            "title": "Test Conversation"
        })
        assert response.status_code == 200
        data = response.json()
        assert "conversation_id" in data
        assert data["title"] == "Test Conversation"

    def test_list_conversations(self):
        """Test listing conversations."""
        response = client.get("/api/v1/ai/conversations")
        assert response.status_code == 200
        data = response.json()
        assert "conversations" in data


class TestAIChat:
    """Test chat endpoint."""

    def test_chat_basic(self):
        """Test basic chat."""
        response = client.post("/api/v1/ai/chat", json={
            "message": "你好",
            "provider": "mock",
            "use_tools": False,
            "use_rag": False,
        })
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert len(data["answer"]) > 0

    def test_chat_with_tools(self):
        """Test chat with tools."""
        response = client.post("/api/v1/ai/chat", json={
            "message": "解释回测结果",
            "provider": "mock",
            "use_tools": True,
            "use_rag": False,
        })
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data


class TestAITools:
    """Test tool endpoints."""

    def test_list_tools(self):
        """Test listing tools."""
        response = client.get("/api/v1/ai/tools")
        assert response.status_code == 200
        data = response.json()
        assert "tools" in data
        assert len(data["tools"]) >= 10

    def test_run_tool(self):
        """Test running a tool."""
        response = client.post("/api/v1/ai/tools/run", json={
            "tool_name": "data_summary",
            "tool_input": {"query_type": "sample_data"},
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"


class TestRAGEndpoints:
    """Test RAG endpoints."""

    def test_reindex(self):
        """Test RAG reindex."""
        response = client.post("/api/v1/ai/rag/reindex")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

    def test_search(self):
        """Test RAG search."""
        # First reindex
        client.post("/api/v1/ai/rag/reindex")
        # Then search
        response = client.post("/api/v1/ai/rag/search", json={
            "query": "Sharpe Ratio",
            "top_k": 3,
        })
        assert response.status_code == 200
        data = response.json()
        assert "matches" in data
