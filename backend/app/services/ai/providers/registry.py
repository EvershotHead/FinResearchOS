"""LLM Provider Registry."""
from typing import Any

from .base import BaseLLMProvider
from .mock_provider import MockProvider
from .openai_compatible import OpenAICompatibleProvider
from .claude_compatible import ClaudeCompatibleProvider
from .local_compatible import LocalCompatibleProvider


class LLMProviderRegistry:
    """Registry for LLM providers."""

    def __init__(self):
        self._providers: dict[str, BaseLLMProvider] = {}
        self._register_defaults()

    def _register_defaults(self):
        """Register default providers."""
        self.register(MockProvider())
        self.register(OpenAICompatibleProvider())
        self.register(ClaudeCompatibleProvider())
        self.register(LocalCompatibleProvider())

    def register(self, provider: BaseLLMProvider) -> None:
        """Register a provider."""
        self._providers[provider.name] = provider

    def get_provider(self, provider_name: str) -> BaseLLMProvider:
        """Get provider by name."""
        if provider_name not in self._providers:
            raise ValueError(f"Unknown provider: {provider_name}")
        return self._providers[provider_name]

    def list_providers(self) -> list[dict]:
        """List all providers with their info."""
        return [p.get_info() for p in self._providers.values()]

    def test_provider(self, provider_name: str) -> dict:
        """Test a provider connection."""
        provider = self.get_provider(provider_name)
        return provider.test_connection()


# Global registry instance
provider_registry = LLMProviderRegistry()
