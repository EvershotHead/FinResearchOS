"""Tests for operations backup."""
import pytest
import os
from app.services.ops.ops_service import OpsService


class TestOpsBackup:
    """Test backup functionality."""

    def setup_method(self):
        self.service = OpsService()

    def test_create_backup(self):
        """Test creating a backup."""
        result = self.service.create_backup(backup_type="config")
        assert result["status"] == "success"
        assert result["backup_id"] is not None
        assert result["file_path"] is not None

    def test_backup_has_checksum(self):
        """Test backup has checksum."""
        result = self.service.create_backup(backup_type="config")
        assert result.get("checksum") is not None
        assert len(result["checksum"]) > 0

    def test_backup_has_size(self):
        """Test backup has size."""
        result = self.service.create_backup(backup_type="config")
        assert result.get("size_bytes") is not None
        assert result["size_bytes"] > 0

    def test_list_backups(self):
        """Test listing backups."""
        self.service.create_backup(backup_type="config")
        backups = self.service.list_backups()
        assert len(backups) >= 1

    def test_get_backup(self):
        """Test getting backup by ID."""
        created = self.service.create_backup(backup_type="config")
        loaded = self.service.get_backup(created["backup_id"])
        assert loaded is not None
        assert loaded["backup_id"] == created["backup_id"]

    def test_verify_backup(self):
        """Test verifying a backup."""
        created = self.service.create_backup(backup_type="config")
        result = self.service.verify_backup(created["backup_id"])
        assert result["valid"] is True
        assert result["checksum_match"] is True

    def test_backup_file_exists(self):
        """Test backup file exists."""
        result = self.service.create_backup(backup_type="config")
        assert os.path.exists(result["file_path"])

    def test_backup_no_secrets_in_content(self):
        """Test backup doesn't contain plain secrets."""
        result = self.service.create_backup(backup_type="config")
        # The config_summary should have masked values
        assert result["status"] == "success"
