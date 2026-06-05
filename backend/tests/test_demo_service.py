"""Tests for demo service."""
import pytest
from app.services.portal.portal_service import PortalService


class TestDemoService:
    """Test demo functionality."""

    def setup_method(self):
        self.service = PortalService()

    def test_get_demo_status(self):
        """Test getting demo status."""
        status = self.service.get_demo_status()
        assert "demo_ready" in status
        assert "sample_data_exists" in status

    def test_setup_demo(self):
        """Test setting up demo."""
        result = self.service.setup_demo()
        assert "status" in result

    def test_run_sample_pipeline(self):
        """Test running sample pipeline."""
        result = self.service.run_sample_pipeline()
        assert "status" in result
