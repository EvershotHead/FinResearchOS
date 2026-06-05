"""Tests for automation task registry."""
import pytest
from app.services.automation.automation_service import AutomationService


class TestTaskRegistry:
    """Test task type registry functionality."""

    def setup_method(self):
        self.service = AutomationService()

    def test_get_task_types(self):
        """Test getting available task types."""
        types = self.service.get_task_types()
        assert len(types) >= 12
        type_names = [t["task_type"] for t in types]
        assert "backtest_run" in type_names
        assert "macro_analysis" in type_names
        assert "data_update" in type_names

    def test_task_types_have_descriptions(self):
        """Test task types have descriptions."""
        types = self.service.get_task_types()
        for t in types:
            assert "display_name" in t
            assert "description" in t
            assert len(t["description"]) > 0
