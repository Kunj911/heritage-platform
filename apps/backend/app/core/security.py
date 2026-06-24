import uuid
from datetime import datetime, timedelta, timezone
from typing import Any
from jose import jwt, JWTError
from app.core.config import settings
from app.core.exceptions import UnauthorizedException
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# Initialize Argon2id password hasher
ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return ph.verify(hashed_password, plain_password)
    except VerifyMismatchError:
        return False
    except Exception as e:
        logger = __import__("logging").getLogger("app.core.security")
        logger.error(f"Password verification error: {e}")
        return False

def create_access_token(
    user_id: str,
    email: str,
    roles: list[str],
    permissions: list[str],
    expires_delta: timedelta | None = None
) -> tuple[str, str]:
    """
    Generates a new access token.
    Returns a tuple of (token_string, jti).
    """
    jti = str(uuid.uuid4())
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
    to_encode = {
        "sub": email,
        "user_id": user_id,
        "roles": roles,
        "permissions": permissions,
        "jti": jti,
        "type": "access",
        "exp": int(expire.timestamp())
    }
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt, jti

def create_refresh_token(
    user_id: str,
    email: str,
    expires_delta: timedelta | None = None
) -> tuple[str, str]:
    """
    Generates a new refresh token.
    Returns a tuple of (token_string, jti).
    """
    jti = str(uuid.uuid4())
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        
    to_encode = {
        "sub": email,
        "user_id": user_id,
        "jti": jti,
        "type": "refresh",
        "exp": int(expire.timestamp())
    }
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt, jti

def decode_token(token: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return payload
    except JWTError:
        raise UnauthorizedException("Could not validate session credentials")

# Backward compatibility alias
decode_access_token = decode_token

# Authorization RBAC scopes validation utility
class PermissionChecker:
    def __init__(self, required_permissions: list[str]) -> None:
        self.required_permissions = required_permissions

    def __call__(self, token_payload: dict[str, Any]) -> bool:
        scopes = token_payload.get("permissions", [])
        for perm in self.required_permissions:
            if perm not in scopes:
                return False
        return True

