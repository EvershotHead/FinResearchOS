"""Governance API router."""
from fastapi import APIRouter, HTTPException
from ..schemas.governance import CreateUserRequest, UpdateUserRequest
from ..services.governance.governance_service import governance_service

router = APIRouter(prefix="/api/v1/governance", tags=["governance"])


# ── Users ───────────────────────────────────────────────────────────────────

@router.get("/users")
async def list_users():
    """List all users."""
    users = governance_service.list_users()
    return {"users": users, "total": len(users)}


@router.post("/users")
async def create_user(request: CreateUserRequest):
    """Create a user."""
    user = governance_service.create_user(request.model_dump())
    return user


@router.get("/users/{user_id}")
async def get_user(user_id: str):
    """Get user by ID."""
    user = governance_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/users/{user_id}")
async def update_user(user_id: str, request: UpdateUserRequest):
    """Update a user."""
    user = governance_service.update_user(user_id, request.model_dump(exclude_unset=True))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ── Permissions ─────────────────────────────────────────────────────────────

@router.get("/permissions/check")
async def check_permission(user_id: str = None, action: str = "read",
                           resource_type: str = "system", resource_id: str = None):
    """Check permission."""
    if not user_id:
        # Default to admin in single-user mode
        users = governance_service.list_users()
        user_id = users[0]["user_id"] if users else "unknown"
    return governance_service.check_permission(user_id, action, resource_type, resource_id)


# ── API Keys ────────────────────────────────────────────────────────────────

@router.get("/api-keys")
async def list_api_keys():
    """List API key records (masked)."""
    keys = governance_service.list_api_keys()
    return {"keys": keys, "total": len(keys)}


@router.post("/api-keys/test")
async def test_api_key(key_id: str):
    """Test an API key."""
    return governance_service.test_api_key(key_id)
