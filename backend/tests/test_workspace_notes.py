"""Tests for workspace note operations."""
import pytest
from app.services.workspace.workspace_service import WorkspaceService


class TestWorkspaceNotes:
    """Test note operations."""

    def setup_method(self):
        self.service = WorkspaceService()
        self.project = self.service.create_project({"title": "Test Project"})

    def test_create_note(self):
        """Test creating a note."""
        note = self.service.create_note(self.project["project_id"], {
            "title": "Research Notes",
            "content_markdown": "## Observations\n\nThe backtest shows...",
        })
        assert note["title"] == "Research Notes"
        assert "note_id" in note

    def test_create_note_with_tags(self):
        """Test creating a note with tags."""
        note = self.service.create_note(self.project["project_id"], {
            "title": "Tagged Note",
            "tags": ["conclusion", "draft"],
        })
        assert "conclusion" in note["tags"]

    def test_create_note_with_linked_items(self):
        """Test creating a note with linked items."""
        note = self.service.create_note(self.project["project_id"], {
            "title": "Linked Note",
            "linked_items": ["item_001", "item_002"],
        })
        assert len(note["linked_items"]) == 2

    def test_list_notes(self):
        """Test listing notes."""
        self.service.create_note(self.project["project_id"], {"title": "Note 1"})
        self.service.create_note(self.project["project_id"], {"title": "Note 2"})
        notes = self.service.list_notes(self.project["project_id"])
        assert len(notes) == 2

    def test_update_note(self):
        """Test updating a note."""
        note = self.service.create_note(self.project["project_id"], {"title": "Old", "content_markdown": "old content"})
        updated = self.service.update_note(note["note_id"], {"title": "New", "content_markdown": "new content"})
        assert updated["title"] == "New"
        assert updated["content_markdown"] == "new content"

    def test_delete_note(self):
        """Test deleting a note."""
        note = self.service.create_note(self.project["project_id"], {"title": "To Delete"})
        self.service.delete_note(note["note_id"])
        notes = self.service.list_notes(self.project["project_id"])
        assert len(notes) == 0
