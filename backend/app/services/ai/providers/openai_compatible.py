"""OpenAI-compatible LLM Provider."""
import json
import os
from typing import Any

from .base import BaseLLMProvider


class OpenAICompatibleProvider(BaseLLMProvider):
    """Provider for OpenAI-compatible APIs (OpenAI, Azure, etc.)."""

    name = "openai_compatible"
    display_name = "OpenAI Compatible"
    requires_api_key = True

    def __init__(self):
        self.api_key = os.environ.get("OPENAI_COMPATIBLE_API_KEY", "")
        self.base_url = os.environ.get("OPENAI_COMPATIBLE_BASE_URL", "https://api.openai.com/v1")
        self.default_model = os.environ.get("OPENAI_COMPATIBLE_MODEL", "gpt-4")

    def chat(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> dict:
        """Send chat request to OpenAI-compatible API."""
        if not self.api_key:
            raise ValueError("OPENAI_COMPATIBLE_API_KEY not configured")

        try:
            import httpx
        except ImportError:
            raise ImportError("httpx is required for OpenAI-compatible provider. Install with: pip install httpx")

        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload: dict[str, Any] = {
            "model": self.default_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        if tools:
            payload["tools"] = tools

        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()

            # Parse response
            choice = data.get("choices", [{}])[0]
            message = choice.get("message", {})

            return {
                "provider": self.name,
                "model": data.get("model", self.default_model),
                "content": message.get("content", ""),
                "tool_calls": message.get("tool_calls", []),
                "usage": data.get("usage", {}),
                "finish_reason": choice.get("finish_reason", "stop"),
            }
        except Exception as e:
            return {
                "provider": self.name,
                "model": self.default_model,
                "content": f"Error calling OpenAI-compatible API: {str(e)}",
                "tool_calls": [],
                "usage": {},
                "finish_reason": "error",
            }

    def is_available(self) -> bool:
        """Check if provider is available."""
        return bool(self.api_key)

    def _is_configured(self) -> bool:
        """Check if provider is configured."""
        return bool(self.api_key)
