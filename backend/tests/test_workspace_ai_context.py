"""Tests for workspace AI context operations."""
import pytest
from app.services.workspace.workspace_service import WorkspaceService


class TestWorkspaceAIContext:
    """Test AI context operations."""

    def setup_method(self):
        self.service = WorkspaceService()
        self.project = self.service.create_project({"title": "AI Context Test"})

    def test_build_project_context(self):
        """Test building project context."""
        context = self.service.build_project_context(self.project["project_id"])
        assert context["project_id"] == self.project["project_id"]
        assert "context_summary" in context
        assert "AI Context Test" in context["context_summary"]

    def test_build_context_with_notes(self):
        """Test context includes notes."""
        self.service.create_note(self.project["project_id"], {"title": "Test Note", "content_markdown": "Content"})
        context = self.service.build_project_context(self.project["project_id"])
        assert len(context["notes_summary"]) > 0

    def test_build_context_with_hypotheses(self):
        """Test context includes hypotheses."""
        self.service.create_hypothesis(self.project["project_id"], {"statement": "Test Hypothesis"})
        context = self.service.build_project_context(self.project["project_id"])
        assert len(context["hypotheses"]) >= 1

    def test_build_context_with_tasks(self):
        """Test context includes open tasks."""
        self.service.create_task(self.project["project_id"], {"title": "Open Task"})
        context = self.service.build_project_context(self.project["project_id"])
        assert len(context["open_tasks"]) >= 1

    def test_build_context_nonexistent_project(self):
        """Test context for nonexistent project."""
        context = self.service.build_project_context("nonexistent")
        assert context["status"] == "error"

    def test_summarize_project_for_llm(self):
        """Test summarizing project for LLM."""
        summary = self.service.summarize_project_for_llm(self.project["project_id"])
        assert "AI Context Test" in summary

    def test_summarize_nonexistent_project(self):
        """Test summarizing nonexistent project."""
        summary = self.service.summarize_project_for_llm("nonexistent")
        assert summary == "未找到项目。"

    def test_generate_research_memo(self):
        """Test generating research memo."""
        memo = self.service.generate_research_memo(self.project["project_id"])
        assert "memo_id" in memo
        assert "AI Context Test" in memo["content"]
        assert "风险声明" in memo["content"]

    def test_generate_memo_with_hypotheses(self):
        """Test memo includes hypotheses."""
        self.service.create_hypothesis(self.project["project_id"], {"statement": "Test Hypothesis"})
        memo = self.service.generate_research_memo(self.project["project_id"])
        assert "Test Hypothesis" in memo["content"]

    def test_generate_memo_nonexistent_project(self):
        """Test memo for nonexistent project."""
        memo = self.service.generate_research_memo("nonexistent")
        assert memo["status"] == "error"
