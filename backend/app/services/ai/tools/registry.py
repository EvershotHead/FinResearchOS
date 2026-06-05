"""AI Tool Registry."""
from typing import Any

from .base import BaseAITool


class AIToolRegistry:
    """Registry for AI tools."""

    def __init__(self):
        self._tools: dict[str, BaseAITool] = {}

    def register(self, tool: BaseAITool) -> None:
        """Register a tool."""
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> BaseAITool:
        """Get tool by name."""
        if name not in self._tools:
            raise ValueError(f"Unknown tool: {name}")
        return self._tools[name]

    def list_tools(self) -> list[dict]:
        """List all tool definitions."""
        return [t.get_definition() for t in self._tools.values()]

    def run_tool(self, name: str, tool_input: dict, context: dict | None = None) -> dict:
        """Run a tool by name.

        Args:
            name: Tool name.
            tool_input: Tool input parameters.
            context: Optional context.

        Returns:
            Tool result dict.
        """
        tool = self.get_tool(name)
        return tool.run(tool_input, context)

    def has_tool(self, name: str) -> bool:
        """Check if tool exists."""
        return name in self._tools


# Global tool registry instance
tool_registry = AIToolRegistry()


def register_all_tools():
    """Register all built-in tools."""
    from .data_summary_tool import DataSummaryTool
    from .asset_analysis_tool import AssetAnalysisTool
    from .factor_result_tool import FactorResultTool
    from .event_study_result_tool import EventStudyResultTool
    from .macro_result_tool import MacroResultTool
    from .portfolio_result_tool import PortfolioResultTool
    from .backtest_result_tool import BacktestResultTool
    from .report_generation_tool import ReportGenerationTool
    from .methodology_lookup_tool import MethodologyLookupTool
    from .sql_readonly_tool import SQLReadonlyTool

    tool_registry.register(DataSummaryTool())
    tool_registry.register(AssetAnalysisTool())
    tool_registry.register(FactorResultTool())
    tool_registry.register(EventStudyResultTool())
    tool_registry.register(MacroResultTool())
    tool_registry.register(PortfolioResultTool())
    tool_registry.register(BacktestResultTool())
    tool_registry.register(ReportGenerationTool())
    tool_registry.register(MethodologyLookupTool())
    tool_registry.register(SQLReadonlyTool())
