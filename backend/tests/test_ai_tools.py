"""Tests for AI tools."""
import pytest
from app.services.ai.tools.base import BaseAITool
from app.services.ai.tools.registry import AIToolRegistry, register_all_tools
from app.services.ai.tools.methodology_lookup_tool import MethodologyLookupTool
from app.services.ai.tools.data_summary_tool import DataSummaryTool
from app.services.ai.tools.backtest_result_tool import BacktestResultTool
from app.services.ai.tools.sql_readonly_tool import SQLReadonlyTool


class TestToolRegistry:
    """Test AIToolRegistry functionality."""

    def setup_method(self):
        self.registry = AIToolRegistry()

    def test_register_tool(self):
        """Test registering a tool."""
        tool = DataSummaryTool()
        self.registry.register(tool)
        assert self.registry.has_tool("data_summary")

    def test_list_tools(self):
        """Test listing tools."""
        register_all_tools()
        from app.services.ai.tools.registry import tool_registry
        tools = tool_registry.list_tools()
        assert len(tools) >= 10

    def test_get_tool(self):
        """Test getting a tool."""
        register_all_tools()
        from app.services.ai.tools.registry import tool_registry
        tool = tool_registry.get_tool("data_summary")
        assert tool.name == "data_summary"

    def test_get_unknown_tool(self):
        """Test getting unknown tool raises error."""
        with pytest.raises(ValueError):
            self.registry.get_tool("unknown")


class TestDataSummaryTool:
    """Test DataSummaryTool."""

    def setup_method(self):
        self.tool = DataSummaryTool()

    def test_list_sample_data(self):
        """Test listing sample data."""
        result = self.tool.run({"query_type": "sample_data"})
        assert result["status"] == "success"
        assert "sample_datasets" in result["data"]

    def test_list_data_sources(self):
        """Test listing data sources."""
        result = self.tool.run({"query_type": "data_sources"})
        assert result["status"] == "success"
        assert "available_sources" in result["data"]


class TestMethodologyLookupTool:
    """Test MethodologyLookupTool."""

    def setup_method(self):
        self.tool = MethodologyLookupTool()

    def test_search_docs(self):
        """Test searching documentation."""
        result = self.tool.run({"query": "Sharpe Ratio", "top_k": 3})
        assert result["status"] == "success"
        assert "matches" in result["data"]

    def test_empty_query(self):
        """Test empty query returns error."""
        result = self.tool.run({"query": ""})
        assert result["status"] == "error"


class TestBacktestResultTool:
    """Test BacktestResultTool."""

    def setup_method(self):
        self.tool = BacktestResultTool()

    def test_no_run_returns_warning(self):
        """Test that no run returns warning."""
        result = self.tool.run({})
        assert result["status"] == "success"
        assert len(result["warnings"]) > 0


class TestSQLReadonlyTool:
    """Test SQLReadonlyTool."""

    def setup_method(self):
        self.tool = SQLReadonlyTool()

    def test_reject_non_select(self):
        """Test rejecting non-SELECT queries."""
        result = self.tool.run({"query": "DELETE FROM ohlcv"})
        assert result["status"] == "error"

    def test_reject_insert(self):
        """Test rejecting INSERT queries."""
        result = self.tool.run({"query": "INSERT INTO ohlcv VALUES (1, 2, 3)"})
        assert result["status"] == "error"

    def test_reject_multiple_statements(self):
        """Test rejecting multiple statements."""
        result = self.tool.run({"query": "SELECT 1; DROP TABLE ohlcv"})
        assert result["status"] == "error"
