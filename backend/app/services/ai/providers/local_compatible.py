"""Local LLM Provider (Ollama, LM Studio, vLLM, etc.)."""
import os
from typing import Any

from .base import BaseLLMProvider


class LocalCompatibleProvider(BaseLLMProvider):
    """Provider for local OpenAI-compatible LLM servers."""

    name = "local_compatible"
    display_name = "Local LLM"
    requires_api_key = False

    def __init__(self):
        self.base_url = os.environ.get("LOCAL_LLM_BASE_URL", "http://localhost:11434/v1")
        self.default_model = os.environ.get("LOCAL_LLM_MODEL", "llama2")
        self.api_key = os.environ.get("LOCAL_LLM_API_KEY", "")

    def chat(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> dict:
        """Send chat request to local LLM server."""
        try:
            import httpx
        except ImportError:
            raise ImportError("httpx is required for local LLM provider. Install with: pip install httpx")

        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {"Content-Type": "application/json"}

        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload: dict[str, Any] = {
            "model": self.default_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        if tools:
            payload["tools"] = tools

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()

            # Parse response (OpenAI-compatible format)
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
                "content": f"Error calling local LLM: {str(e)}",
                "tool_calls": [],
                "usage": {},
                "finish_reason": "error",
            }

    def is_available(self) -> bool:
        """Check if local server is reachable."""
        try:
            import httpx
            url = f"{self.base_url.rstrip('/')}/models"
            with httpx.Client(timeout=5.0) as client:
                response = client.get(url)
                return response.status_code == 200
        except Exception:
            return False

    def _is_configured(self) -> bool:
        """Check if provider is configured."""
        return bool(self.base_url)
