"""Tests for AI providers."""
import pytest
from app.services.ai.providers.base import BaseLLMProvider
from app.services.ai.providers.mock_provider import MockProvider
from app.services.ai.providers.registry import LLMProviderRegistry


class TestMockProvider:
    """Test MockProvider functionality."""

    def setup_method(self):
        self.provider = MockProvider()

    def test_provider_info(self):
        """Test provider info."""
        info = self.provider.get_info()
        assert info["name"] == "mock"
        assert info["display_name"] == "Mock Provider"
        assert info["available"] is True
        assert info["requires_api_key"] is False
        assert info["configured"] is True

    def test_chat_returns_content(self):
        """Test that chat returns content."""
        messages = [{"role": "user", "content": "Hello"}]
        result = self.provider.chat(messages)
        assert "content" in result
        assert len(result["content"]) > 0
        assert result["provider"] == "mock"

    def test_chat_with_tool_context(self):
        """Test chat with tool result context."""
        messages = [
            {"role": "system", "content": "Tool result: backtest_summary"},
            {"role": "user", "content": "解释这个回测结果"},
        ]
        result = self.provider.chat(messages)
        assert "content" in result
        assert len(result["content"]) > 0

    def test_chat_metric_explanation(self):
        """Test metric explanation."""
        messages = [{"role": "user", "content": "Sharpe Ratio 是什么？"}]
        result = self.provider.chat(messages)
        assert "sharpe" in result["content"].lower() or "Sharpe" in result["content"]

    def test_chat_system_usage(self):
        """Test system usage question."""
        messages = [{"role": "user", "content": "你能做什么？"}]
        result = self.provider.chat(messages)
        assert "FinResearchOS" in result["content"]

    def test_is_available(self):
        """Test provider availability."""
        assert self.provider.is_available() is True

    def test_generate_report_section(self):
        """Test report section generation."""
        context = {
            "module": "backtest",
            "metrics": {"total_return": 0.15, "sharpe_ratio": 1.2},
        }
        result = self.provider.generate_report_section(context, "summary")
        assert len(result) > 0


class TestProviderRegistry:
    """Test LLMProviderRegistry functionality."""

    def setup_method(self):
        self.registry = LLMProviderRegistry()

    def test_list_providers(self):
        """Test listing providers."""
        providers = self.registry.list_providers()
        assert len(providers) >= 1
        names = [p["name"] for p in providers]
        assert "mock" in names

    def test_get_mock_provider(self):
        """Test getting mock provider."""
        provider = self.registry.get_provider("mock")
        assert provider.name == "mock"

    def test_get_unknown_provider(self):
        """Test getting unknown provider raises error."""
        with pytest.raises(ValueError):
            self.registry.get_provider("unknown")

    def test_test_provider(self):
        """Test testing a provider."""
        result = self.registry.test_provider("mock")
        assert result["provider"] == "mock"
        assert result["status"] == "success"
