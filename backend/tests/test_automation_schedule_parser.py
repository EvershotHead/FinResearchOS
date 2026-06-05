"""Tests for automation schedule parser."""
import pytest
from datetime import datetime, timedelta
from app.services.automation.automation_service import AutomationService


class TestScheduleParser:
    """Test schedule parsing functionality."""

    def setup_method(self):
        self.service = AutomationService()

    def test_manual_schedule_returns_none(self):
        """Test manual schedule returns no next_run."""
        result = self.service.parse_schedule({"schedule_type": "manual"})
        assert result is None

    def test_once_schedule_parses_run_at(self):
        """Test once schedule parses run_at."""
        run_at = (datetime.now() + timedelta(hours=1)).isoformat()
        result = self.service.parse_schedule({"schedule_type": "once", "run_at": run_at})
        assert result is not None

    def test_interval_schedule_seconds(self):
        """Test interval schedule with seconds."""
        result = self.service.parse_schedule({"schedule_type": "interval", "interval_seconds": 60})
        assert result is not None
        assert result > datetime.now()

    def test_interval_schedule_minutes(self):
        """Test interval schedule with minutes."""
        result = self.service.parse_schedule({"schedule_type": "interval", "interval_minutes": 5})
        assert result is not None

    def test_interval_schedule_hours(self):
        """Test interval schedule with hours."""
        result = self.service.parse_schedule({"schedule_type": "interval", "interval_hours": 1})
        assert result is not None

    def test_interval_schedule_days(self):
        """Test interval schedule with days."""
        result = self.service.parse_schedule({"schedule_type": "interval", "interval_days": 1})
        assert result is not None

    def test_interval_schedule_no_fields_returns_none(self):
        """Test interval schedule with no fields returns None."""
        result = self.service.parse_schedule({"schedule_type": "interval"})
        assert result is None

    def test_cron_schedule_parses(self):
        """Test cron schedule parsing."""
        result = self.service.parse_schedule({"schedule_type": "cron", "cron_expression": "0 9 * * 1"})
        assert result is not None

    def test_cron_schedule_invalid_returns_none(self):
        """Test invalid cron returns None."""
        result = self.service.parse_schedule({"schedule_type": "cron", "cron_expression": "invalid"})
        assert result is None

    def test_cron_schedule_empty_returns_none(self):
        """Test empty cron returns None."""
        result = self.service.parse_schedule({"schedule_type": "cron", "cron_expression": ""})
        assert result is None

    def test_validate_interval_requires_fields(self):
        """Test interval validation requires at least one field."""
        errors = self.service.validate_schedule({"schedule_type": "interval"})
        assert len(errors) > 0

    def test_validate_cron_requires_expression(self):
        """Test cron validation requires expression."""
        errors = self.service.validate_schedule({"schedule_type": "cron"})
        assert len(errors) > 0

    def test_validate_cron_checks_format(self):
        """Test cron validation checks format."""
        errors = self.service.validate_schedule({"schedule_type": "cron", "cron_expression": "1 2 3"})
        assert len(errors) > 0

    def test_validate_once_requires_run_at(self):
        """Test once validation requires run_at."""
        errors = self.service.validate_schedule({"schedule_type": "once"})
        assert len(errors) > 0

    def test_validate_valid_schedule_no_errors(self):
        """Test valid schedule has no errors."""
        errors = self.service.validate_schedule({"schedule_type": "cron", "cron_expression": "0 9 * * 1"})
        assert len(errors) == 0
