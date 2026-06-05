"""Tests for workspace item operations."""
import pytest
from app.services.workspace.workspace_service import WorkspaceService


class TestWorkspaceItems:
    """Test project item operations."""

    def setup_method(self):
        self.service = WorkspaceService()
        self.project = self.service.create_project({"title": "Test Project"})

    def test_add_backtest_run_item(self):
        """Test adding a backtest run item."""
        item = self.service.add_item(self.project["project_id"], {
            "item_type": "backtest_run",
            "title": "Momentum Backtest",
            "source_module": "backtestlab",
            "source_run_id": "nonexistent_run",
        })
        assert item["item_type"] == "backtest_run"
        assert item["title"] == "Momentum Backtest"

    def test_add_macro_run_item(self):
        """Test adding a macro run item."""
        item = self.service.add_item(self.project["project_id"], {
            "item_type": "macro_run",
            "title": "Macro Analysis",
            "source_module": "macrolab",
            "source_run_id": "nonexistent_run",
        })
        assert item["item_type"] == "macro_run"

    def test_add_report_item(self):
        """Test adding a report item."""
        item = self.service.add_item(self.project["project_id"], {
            "item_type": "report",
            "title": "Backtest Report",
            "source_report_id": "report_001",
        })
        assert item["item_type"] == "report"

    def test_list_items(self):
        """Test listing items."""
        self.service.add_item(self.project["project_id"], {"item_type": "backtest_run", "title": "Run 1"})
        self.service.add_item(self.project["project_id"], {"item_type": "macro_run", "title": "Run 2"})
        items = self.service.list_items(self.project["project_id"])
        assert len(items) == 2

    def test_list_items_filter_type(self):
        """Test listing items with type filter."""
        self.service.add_item(self.project["project_id"], {"item_type": "backtest_run", "title": "Run 1"})
        self.service.add_item(self.project["project_id"], {"item_type": "macro_run", "title": "Run 2"})
        backtest_items = self.service.list_items(self.project["project_id"], "backtest_run")
        assert len(backtest_items) == 1

    def test_remove_item(self):
        """Test removing an item."""
        item = self.service.add_item(self.project["project_id"], {"item_type": "report", "title": "Report"})
        self.service.remove_item(self.project["project_id"], item["item_id"])
        items = self.service.list_items(self.project["project_id"])
        assert len(items) == 0

    def test_pin_item(self):
        """Test pinning an item."""
        item = self.service.add_item(self.project["project_id"], {"item_type": "backtest_run", "title": "Run"})
        pinned = self.service.pin_item(self.project["project_id"], item["item_id"], True)
        assert pinned["pinned"] is True

    def test_unpin_item(self):
        """Test unpinning an item."""
        item = self.service.add_item(self.project["project_id"], {"item_type": "backtest_run", "title": "Run", "pinned": True})
        unpinned = self.service.pin_item(self.project["project_id"], item["item_id"], False)
        assert unpinned["pinned"] is False

    def test_resolve_item_summary_no_run(self):
        """Test resolving item summary when run doesn't exist."""
        item = self.service.add_item(self.project["project_id"], {
            "item_type": "backtest_run",
            "title": "Run",
            "source_run_id": "nonexistent",
        })
        summary = self.service.resolve_item_summary(item)
        assert summary["status"] == "not_found"

    def test_resolve_item_summary_no_run_id(self):
        """Test resolving item summary when no run_id."""
        item = {"item_type": "backtest_run", "title": "Run"}
        summary = self.service.resolve_item_summary(item)
        assert summary["status"] == "no_run_id"
