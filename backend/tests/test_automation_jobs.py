"""Tests for automation job implementations."""
import pytest
from app.services.automation.automation_service import AutomationService


class TestAutomationJobs:
    """Test individual job implementations."""

    def setup_method(self):
        self.service = AutomationService()

    def test_data_quality_job(self):
        """Test data quality check job."""
        task = self.service.create_task({
            "name": "Quality Check",
            "task_type": "data_quality_check",
            "config": {"dataset_source": "sample"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"

    def test_macro_analysis_job(self):
        """Test macro analysis job."""
        task = self.service.create_task({
            "name": "Macro Analysis",
            "task_type": "macro_analysis",
            "config": {"macro_source": "sample"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"
        assert "macro_run_id" in result.get("result_summary", {})

    def test_backtest_job(self):
        """Test backtest job."""
        task = self.service.create_task({
            "name": "Backtest",
            "task_type": "backtest_run",
            "config": {"strategy_type": "momentum_rotation", "price_source": "sample"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"
        assert "backtest_run_id" in result.get("result_summary", {})

    def test_report_generation_job(self):
        """Test report generation job."""
        task = self.service.create_task({
            "name": "Report",
            "task_type": "report_generation",
            "config": {"report_type": "workspace_project"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"

    def test_ai_summary_job(self):
        """Test AI summary job."""
        task = self.service.create_task({
            "name": "AI Summary",
            "task_type": "ai_summary",
            "config": {"provider": "mock", "summary_type": "workspace_project"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"

    def test_workspace_export_job(self):
        """Test workspace export job."""
        task = self.service.create_task({
            "name": "Export",
            "task_type": "workspace_export",
            "config": {"format": "markdown"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"

    def test_asset_analysis_job(self):
        """Test asset analysis job."""
        task = self.service.create_task({
            "name": "Asset Analysis",
            "task_type": "asset_analysis",
            "config": {"symbol": "CSI300", "data_source": "sample"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"

    def test_factor_analysis_job(self):
        """Test factor analysis job."""
        task = self.service.create_task({
            "name": "Factor Analysis",
            "task_type": "factor_analysis",
            "config": {"factors": ["momentum_20"], "data_source": "sample"},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"

    def test_data_update_job(self):
        """Test data update job."""
        task = self.service.create_task({
            "name": "Data Update",
            "task_type": "data_update",
            "config": {"data_source": "sample", "fallback_to_sample": True},
        })
        result = self.service.run_task(task["task_id"])
        assert result["status"] == "success"
