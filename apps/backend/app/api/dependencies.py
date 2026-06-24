import uuid as uuid_lib
import time
import logging
from threading import Lock
from fastapi import Depends, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from cachetools import TTLCache

from app.core.database import get_db
from app.core.security import decode_token
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.models.auth import User, Role
from app.services.authorization import AuthorizationService

logger = logging.getLogger("app.dependencies")

MEDIA_TYPE_PERMISSION_MAP = {
    "image": "media.create.image",
    "document": "media.create.document",
    "audio": "media.create.audio",
    "video": "media.create.video",
    "model_3d": "media.create.model_3d",
}

security_scheme = HTTPBearer(auto_error=False)

# Thread-safe TTL cache: max 500 entries, 30-second TTL
# Uses LRU eviction — never does a thundering-herd full clear
_user_cache: TTLCache = TTLCache(maxsize=500, ttl=30)
_cache_lock = Lock()

async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    # Try cookie first, then fall back to Authorization header
    token = None
    if credentials:
        token = credentials.credentials
    if not token:
        token = request.cookies.get("access_token")
    if not token:
        raise UnauthorizedException("Missing authentication credentials")
    
    payload = decode_token(token)
    
    if payload.get("type") != "access":
        raise UnauthorizedException("Invalid token type: Access token required")
    
    user_id = payload.get("user_id")
    if not user_id:
        raise UnauthorizedException("Malformed access token payload")
    
    try:
        user_id = uuid_lib.UUID(user_id)
    except (ValueError, AttributeError):
        raise UnauthorizedException("Malformed user identifier in token")

    user_id_str = str(user_id)

    # Thread-safe cache hit: skip DB query entirely
    with _cache_lock:
        cached = _user_cache.get(user_id_str)
        if cached:
            return cached

    query = await db.execute(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles).selectinload(Role.permissions))
    )
    user = query.scalars().first()
    
    if not user or user.deleted_at is not None:
        raise UnauthorizedException("User profile not found or deleted")
        
    if user.status != "active":
        raise UnauthorizedException(f"Access denied: User status is currently {user.status}")

    # Populate all lazy attributes so the ORM object is safe to use across sessions
    _ = user.roles
    for role in user.roles:
        _ = role.permissions

    with _cache_lock:
        _user_cache[user_id_str] = user
    return user

def require_role(role_name: str):
    async def dependency(current_user: User = Depends(get_current_user)) -> User:
        user_roles = [role.name for role in current_user.roles]
        if not AuthorizationService.has_role(user_roles, role_name):
            raise ForbiddenException(f"Action requires role role hierarchy membership of: '{role_name}'")
        return current_user
    return dependency

def require_permission(permission_name: str):
    async def dependency(current_user: User = Depends(get_current_user)) -> User:
        user_permissions = []
        for role in current_user.roles:
            for perm in role.permissions:
                user_permissions.append(perm.name)
        if not AuthorizationService.has_permission(user_permissions, permission_name):
            raise ForbiddenException(f"Action requires permission grant: '{permission_name}'")
        return current_user
    return dependency

def require_permission_for_media_type(base_permission: str):
    async def dependency(current_user: User = Depends(get_current_user)) -> User:
        user_permissions = []
        for role in current_user.roles:
            for perm in role.permissions:
                user_permissions.append(perm.name)
        if not AuthorizationService.has_permission(user_permissions, base_permission):
            raise ForbiddenException(f"Action requires permission grant: '{base_permission}'")
        return current_user
    return dependency

def get_user_permissions(current_user: User) -> list[str]:
    perms = set()
    for role in current_user.roles:
        for perm in role.permissions:
            perms.add(perm.name)
    return list(perms)

async def require_hard_delete_permission(current_user: User = Depends(get_current_user)) -> User:
    role_names = [r.name for r in current_user.roles]
    if not AuthorizationService.has_role(role_names, "PlatformAdministrator"):
        raise ForbiddenException("Hard delete requires PlatformAdministrator role or higher")
    return current_user
