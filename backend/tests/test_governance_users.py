"""Tests for governance users."""
import pytest
from app.services.governance.governance_service import GovernanceService


class TestGovernanceUsers:
    """Test user management functionality."""

    def setup_method(self):
        self.service = GovernanceService()

    def test_get_default_user(self):
        """Test getting default admin user in single-user mode."""
        user = self.service.get_or_create_default_user()
        assert user["username"] == "admin"
        assert user["role"] == "admin"

    def test_list_users(self):
        """Test listing users."""
        users = self.service.list_users()
        assert len(users) >= 1

    def test_create_user(self):
        """Test creating a user."""
        user = self.service.create_user({"username": "researcher1", "role": "researcher"})
        assert user["username"] == "researcher1"
        assert user["role"] == "researcher"

    def test_update_user(self):
        """Test updating a user."""
        user = self.service.create_user({"username": "test_user"})
        updated = self.service.update_user(user["user_id"], {"role": "viewer"})
        assert updated["role"] == "viewer"

    def test_single_user_mode_allows_all(self):
        """Test single-user mode allows all permissions."""
        user = self.service.get_or_create_default_user()
        result = self.service.check_permission(user["user_id"], "delete", "system")
        assert result["allowed"] is True

    def test_permission_viewer_read_only(self):
        """Test viewer has read-only access."""
        # Temporarily disable single-user mode
        original = self.service._single_user_mode
        self.service._single_user_mode = False
        try:
            user = self.service.create_user({"username": "viewer1", "role": "viewer"})
            # Read allowed
            result = self.service.check_permission(user["user_id"], "read", "data")
            assert result["allowed"] is True
            # Write denied
            result = self.service.check_permission(user["user_id"], "delete", "data")
            assert result["allowed"] is False
        finally:
            self.service._single_user_mode = original

    def test_permission_researcher(self):
        """Test researcher permissions."""
        # Temporarily disable single-user mode
        original = self.service._single_user_mode
        self.service._single_user_mode = False
        try:
            user = self.service.create_user({"username": "researcher1", "role": "researcher"})
            # Normal action allowed
            result = self.service.check_permission(user["user_id"], "run_analysis", "backtest")
            assert result["allowed"] is True
            # Admin-only denied
            result = self.service.check_permission(user["user_id"], "delete_user", "user")
            assert result["allowed"] is False
        finally:
            self.service._single_user_mode = original
