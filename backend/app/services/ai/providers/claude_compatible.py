"""Claude-compatible LLM Provider."""
import os
from typing import Any

from .base import BaseLLMProvider


class ClaudeCompatibleProvider(BaseLLMProvider):
    """Provider for Claude-compatible APIs (Anthropic, etc.)."""

    name = "claude_compatible"
    display_name = "Claude Compatible"
    requires_api_key = True

    def __init__(self):
        self.api_key = os.environ.get("CLAUDE_API_KEY", "")
        self.base_url = os.environ.get("CLAUDE_BASE_URL", "https://api.anthropic.com")
        self.default_model = os.environ.get("CLAUDE_MODEL", "claude-3-sonnet-20240229")

    def chat(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> dict:
        """Send chat request to Claude-compatible API."""
        if not self.api_key:
            raise ValueError("CLAUDE_API_KEY not configured")

        try:
            import httpx
        except ImportError:
            raise ImportError("httpx is required for Claude-compatible provider. Install with: pip install httpx")

        url = f"{self.base_url.rstrip('/')}/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

        # Convert messages format for Claude
        system_msg = ""
        claude_messages = []
        for msg in messages:
            if msg.get("role") == "system":
                system_msg = msg.get("content", "")
            else:
                claude_messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", ""),
                })

        payload: dict[str, Any] = {
            "model": self.default_model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": claude_messages,
        }

        if system_msg:
            payload["system"] = system_msg

        # Claude tool format is different
        if tools:
            claude_tools = []
            for tool in tools:
                claude_tools.append({
                    "name": tool.get("name", ""),
                    "description": tool.get("description", ""),
                    "input_schema": tool.get("input_schema", {}),
                })
            payload["tools"] = claude_tools

        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()

            # Parse Claude response
            content_blocks = data.get("content", [])
            text_content = ""
            tool_calls = []

            for block in content_blocks:
                if block.get("type") == "text":
                    text_content += block.get("text", "")
                elif block.get("type") == "tool_use":
                    tool_calls.append({
                        "id": block.get("id", ""),
                        "type": "function",
                        "function": {
                            "name": block.get("name", ""),
                            "arguments": json.dumps(block.get("input", {})),
                        },
                    })

            return {
                "provider": self.name,
                "model": data.get("model", self.default_model),
                "content": text_content,
                "tool_calls": tool_calls,
                "usage": data.get("usage", {}),
                "finish_reason": data.get("stop_reason", "stop"),
            }
        except Exception as e:
            return {
                "provider": self.name,
                "model": self.default_model,
                "content": f"Error calling Claude-compatible API: {str(e)}",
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
