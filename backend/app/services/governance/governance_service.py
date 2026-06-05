"""Governance Service - manages users, permissions, and API keys."""
import json
import os
import uuid
from datetime import datetime
from typing import Any, Optional

from ..ops.ops_service import mask_secret


class GovernanceService:
    """Main service for Governance functionality."""

    def __init__(self):
        self.store_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data", "governance"
        )
        os.makedirs(self.store_dir, exist_ok=True)
        self._users_file = os.path.join(self.store_dir, "users.json")
        self._api_keys_file = os.path.join(self.store_dir, "api_keys.json")
        self._single_user_mode = os.environ.get("SINGLE_USER_MODE", "true").lower() == "true"

    # ── Persistence helpers ─────────────────────────────────────────────

    def _load_json(self, filepath: str) -> list:
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_json(self, filepath: str, data: list):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    def _gen_id(self, prefix: str) -> str:
        return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

    # ── Users ───────────────────────────────────────────────────────────

    def get_or_create_default_user(self) -> dict:
        """Get or create default admin user for single-user mode."""
        users = self._load_json(self._users_file)
        if users:
            return users[0]

        # Create default admin
        now = datetime.now().isoformat()
        user = {
            "user_id": "user_admin_default",
            "username": "admin",
            "display_name": "Administrator",
            "email": None,
            "role": "admin",
            "is_active": True,
            "created_at": now,
            "updated_at": now,
            "metadata": {"single_user_mode": True},
        }
        users.append(user)
        self._save_json(self._users_file, users)
        return user

    def list_users(self) -> list:
        """List all users."""
        users = self._load_json(self._users_file)
        if not users and self._single_user_mode:
            users = [self.get_or_create_default_user()]
        return users

    def get_user(self, user_id: str) -> Optional[dict]:
        """Get user by ID."""
        users = self.list_users()
        for u in users:
            if u.get("user_id") == user_id:
                return u
        return None

    def create_user(self, request: dict) -> dict:
        """Create a user."""
        now = datetime.now().isoformat()
        user = {
            "user_id": self._gen_id("user"),
            "username": request.get("username", ""),
            "display_name": request.get("display_name"),
            "email": request.get("email"),
            "role": request.get("role", "researcher"),
            "is_active": True,
            "created_at": now,
            "updated_at": now,
            "metadata": {},
        }
        users = self._load_json(self._users_file)
        users.append(user)
        self._save_json(self._users_file, users)
        return user

    def update_user(self, user_id: str, request: dict) -> Optional[dict]:
        """Update a user."""
        users = self._load_json(self._users_file)
        for i, u in enumerate(users):
            if u.get("user_id") == user_id:
                for key, value in request.items():
                    if value is not None:
                        u[key] = value
                u["updated_at"] = datetime.now().isoformat()
                users[i] = u
                self._save_json(self._users_file, users)
                return u
        return None

    # ── Permissions ─────────────────────────────────────────────────────

    def check_permission(self, user_id: str, action: str, resource_type: str,
                         resource_id: str = None) -> dict:
        """Check if a user has permission for an action."""
        # Single-user mode: admin has all permissions
        if self._single_user_mode:
            return {
                "user_id": user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "allowed": True,
                "reason": "single-user admin mode",
            }

        user = self.get_user(user_id)
        if not user:
            return {
                "user_id": user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "allowed": False,
                "reason": "user not found",
            }

        if not user.get("is_active", False):
            return {
                "user_id": user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "allowed": False,
                "reason": "user is disabled",
            }

        role = user.get("role", "viewer")

        # Admin: all allowed
        if role == "admin":
            return {"user_id": user_id, "action": action, "resource_type": resource_type,
                    "resource_id": resource_id, "allowed": True, "reason": "admin role"}

        # Viewer: read-only
        if role == "viewer":
            read_actions = {"read", "list", "get", "view", "query"}
            if action.lower() in read_actions:
                return {"user_id": user_id, "action": action, "resource_type": resource_type,
                        "resource_id": resource_id, "allowed": True, "reason": "viewer read access"}
            return {"user_id": user_id, "action": action, "resource_type": resource_type,
                    "resource_id": resource_id, "allowed": False, "reason": "viewer cannot perform write actions"}

        # Researcher: most operations allowed
        if role == "researcher":
            admin_only = {"delete_user", "change_role", "manage_system"}
            if action.lower() in admin_only:
                return {"user_id": user_id, "action": action, "resource_type": resource_type,
                        "resource_id": resource_id, "allowed": False, "reason": "admin-only action"}
            return {"user_id": user_id, "action": action, "resource_type": resource_type,
                    "resource_id": resource_id, "allowed": True, "reason": "researcher access"}

        return {"user_id": user_id, "action": action, "resource_type": resource_type,
                "resource_id": resource_id, "allowed": False, "reason": "unknown role"}

    # ── API Keys ────────────────────────────────────────────────────────

    def list_api_keys(self) -> list:
        """List API key records (masked)."""
        # Read from environment
        keys = []
        env_keys = [
            {"name": "TUSHARE_TOKEN", "provider": "tushare", "env_var": "TUSHARE_TOKEN"},
            {"name": "OpenAI API Key", "provider": "openai", "env_var": "OPENAI_COMPATIBLE_API_KEY"},
            {"name": "Claude API Key", "provider": "claude", "env_var": "CLAUDE_API_KEY"},
            {"name": "Local LLM Key", "provider": "local", "env_var": "LOCAL_LLM_API_KEY"},
        ]

        for ek in env_keys:
            value = os.environ.get(ek["env_var"], "")
            keys.append({
                "key_id": ek["env_var"],
                "name": ek["name"],
                "provider": ek["provider"],
                "masked_value": mask_secret(value) if value else "not configured",
                "status": "active" if value else "not_configured",
                "configured": bool(value),
            })

        return keys

    def test_api_key(self, key_id: str) -> dict:
        """Test an API key connection."""
        keys = self.list_api_keys()
        for k in keys:
            if k["key_id"] == key_id:
                if not k["configured"]:
                    return {"key_id": key_id, "provider": k["provider"], "status": "not_configured", "message": "Key not configured"}
                return {"key_id": key_id, "provider": k["provider"], "status": "configured", "message": "Key is configured (connection test not implemented)"}
        return {"key_id": key_id, "status": "unknown", "message": "Key not found"}


# Global governance service instance
governance_service = GovernanceService()
