"""Governance Pydantic schemas."""
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────────

class UserRole(str, Enum):
    admin = "admin"
    researcher = "researcher"
    viewer = "viewer"


# ── User Models ────────────────────────────────────────────────────────────

class User(BaseModel):
    user_id: str
    username: str
    display_name: Optional[str] = None
    email: Optional[str] = None
    role: UserRole = UserRole.admin
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    metadata: dict = {}


class CreateUserRequest(BaseModel):
    username: str
    display_name: Optional[str] = None
    email: Optional[str] = None
    role: UserRole = UserRole.researcher
    password: Optional[str] = None


class UpdateUserRequest(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class PermissionCheck(BaseModel):
    user_id: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    allowed: bool = True
    reason: Optional[str] = None


# ── API Key Models ─────────────────────────────────────────────────────────

class ApiKeyRecord(BaseModel):
    key_id: str
    name: str
    provider: str
    masked_value: str
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    last_used_at: Optional[datetime] = None
    metadata: dict = {}


class ApiKeyTestResult(BaseModel):
    key_id: str
    provider: str
    status: str
    message: str
    latency_ms: Optional[int] = None


# ── Response Models ────────────────────────────────────────────────────────

class UserListResponse(BaseModel):
    users: list[dict] = []
    total: int = 0
