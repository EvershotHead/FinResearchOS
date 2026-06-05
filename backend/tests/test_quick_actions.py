"""Tests for quick actions."""
import pytest
from app.services.portal.portal_service import PortalService


class TestQuickActions:
    """Test quick actions functionality."""

    def setup_method(self):
        self.service = PortalService()

    def test_get_quick_actions(self):
        """Test getting quick actions."""
        actions = self.service.get_quick_actions()
        assert len(actions) >= 10

    def test_quick_actions_have_ids(self):
        """Test quick actions have IDs."""
        actions = self.service.get_quick_actions()
        for a in actions:
            assert "action_id" in a
            assert "label" in a

    def test_quick_actions_have_paths(self):
        """Test navigate actions have paths."""
        actions = self.service.get_quick_actions()
        navigate_actions = [a for a in actions if a["action_type"] == "navigate"]
        for a in navigate_actions:
            assert "path" in a
