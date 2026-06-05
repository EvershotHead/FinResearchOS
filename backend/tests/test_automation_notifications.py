"""Tests for automation notifications."""
import pytest
from app.services.automation.automation_service import AutomationService


class TestAutomationNotifications:
    """Test notification functionality."""

    def setup_method(self):
        self.service = AutomationService()

    def test_failed_task_generates_notification(self):
        """Test that failed tasks generate notifications."""
        task = self.service.create_task({
            "name": "Fail Notify",
            "task_type": "unknown_type",
            "notification_config": {"on_failure": True, "channels": ["in_app"]},
        })
        self.service.run_task(task["task_id"])
        notifications = self.service.get_notifications({"task_id": task["task_id"]})
        assert len(notifications) >= 1
        assert notifications[0]["level"] == "error"

    def test_notification_mark_read(self):
        """Test marking notification as read."""
        task = self.service.create_task({
            "name": "Read Test",
            "task_type": "unknown_type",
            "notification_config": {"on_failure": True},
        })
        self.service.run_task(task["task_id"])
        notifications = self.service.get_notifications()
        if notifications:
            n_id = notifications[0]["notification_id"]
            result = self.service.mark_notification_read(n_id)
            assert result["status"] == "read"

    def test_mark_all_notifications_read(self):
        """Test marking all notifications as read."""
        # Create some notifications
        self.service.create_task({"name": "N1", "task_type": "unknown_type", "notification_config": {"on_failure": True}})
        self.service.run_task(self.service.list_tasks()[-1]["task_id"])

        result = self.service.mark_all_notifications_read()
        assert result["status"] == "success"

    def test_notification_content_no_secrets(self):
        """Test that notifications don't contain secrets."""
        task = self.service.create_task({
            "name": "Safety Test Task",
            "task_type": "unknown_type",
            "notification_config": {"on_failure": True},
        })
        self.service.run_task(task["task_id"])
        notifications = self.service.get_notifications()
        for n in notifications:
            msg = n.get("message", "").lower()
            assert "api_key" not in msg
            assert "password" not in msg
            assert "token" not in msg
