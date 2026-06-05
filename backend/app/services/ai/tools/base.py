"""Base AI Tool abstract class."""
from abc import ABC, abstractmethod
from typing import Any


class BaseAITool(ABC):
    """Abstract base class for AI tools."""

    name: str = "base_tool"
    description: str = "Base tool"
    input_schema: dict = {}

    @abstractmethod
    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute the tool.

        Args:
            tool_input: Tool input parameters.
            context: Optional context (conversation_id, etc.).

        Returns:
            Dict with keys: tool_name, status, summary, data, citations, warnings, display_type.
        """
        pass

    def get_definition(self) -> dict:
        """Get tool definition for LLM function calling."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
        }

    def _success_result(
        self,
        summary: dict = None,
        data: dict = None,
        citations: list = None,
        warnings: list = None,
        display_type: str = "text",
    ) -> dict:
        """Create a success result."""
        return {
            "tool_name": self.name,
            "status": "success",
            "summary": summary or {},
            "data": data or {},
            "citations": citations or [],
            "warnings": warnings or [],
            "display_type": display_type,
        }

    def _error_result(self, error_message: str) -> dict:
        """Create an error result."""
        return {
            "tool_name": self.name,
            "status": "error",
            "summary": {"error": error_message},
            "data": {},
            "citations": [],
            "warnings": [error_message],
            "display_type": "text",
        }
