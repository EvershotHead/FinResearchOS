"""Base LLM Provider abstract class."""
from abc import ABC, abstractmethod
from typing import Any


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    name: str = "base"
    display_name: str = "Base Provider"
    requires_api_key: bool = False

    @abstractmethod
    def chat(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> dict:
        """Send chat messages to LLM and return response.

        Args:
            messages: List of message dicts with 'role' and 'content'.
            tools: Optional list of tool definitions.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens in response.
            stream: Whether to stream response.

        Returns:
            Dict with keys: provider, model, content, tool_calls, usage, finish_reason.
        """
        pass

    def summarize(self, text: str, max_tokens: int = 1000) -> str:
        """Summarize text. Default implementation uses chat."""
        messages = [
            {"role": "system", "content": "Summarize the following text concisely."},
            {"role": "user", "content": text},
        ]
        result = self.chat(messages, max_tokens=max_tokens)
        return result.get("content", "")

    def generate_report_section(self, context: dict, section_type: str) -> str:
        """Generate a report section based on context.

        Args:
            context: Dict with analysis results and metadata.
            section_type: Type of section (summary, methodology, risk, conclusion).

        Returns:
            Generated markdown text.
        """
        from ..prompts.report_prompts import get_report_prompt

        prompt = get_report_prompt(section_type, context)
        messages = [
            {"role": "system", "content": "You are a financial research report writer. Write professional, objective analysis."},
            {"role": "user", "content": prompt},
        ]
        result = self.chat(messages, max_tokens=1500)
        return result.get("content", "")

    def is_available(self) -> bool:
        """Check if this provider is available."""
        return True

    def get_info(self) -> dict:
        """Get provider info."""
        return {
            "name": self.name,
            "display_name": self.display_name,
            "available": self.is_available(),
            "requires_api_key": self.requires_api_key,
            "configured": self._is_configured(),
        }

    def _is_configured(self) -> bool:
        """Check if provider is properly configured."""
        if not self.requires_api_key:
            return True
        return False

    def test_connection(self) -> dict:
        """Test provider connection."""
        try:
            result = self.chat(
                [{"role": "user", "content": "Hello, are you available?"}],
                max_tokens=50,
            )
            return {
                "provider": self.name,
                "status": "success",
                "latency_ms": 0,
                "message": "Provider is available",
            }
        except Exception as e:
            return {
                "provider": self.name,
                "status": "error",
                "latency_ms": 0,
                "message": str(e),
            }
