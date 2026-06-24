import uuid
import re
from datetime import datetime, timezone, timedelta
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from sqlalchemy.orm import selectinload

from app.models.auth import User, Role, RefreshToken, AuditEvent, user_roles
from app.core.exceptions import (
    AppException,
    UnauthorizedException,
    ValidationException,
    NotFoundException
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token
)
from app.core.config import settings

class PasswordValidationService:
    @staticmethod
    def validate(password: str) -> None:
        if len(password) < 12:
            raise ValidationException("Password must be at least 12 characters long")
        
        if not re.search(r"[A-Z]", password):
            raise ValidationException("Password must contain at least one uppercase letter")
            
        if not re.search(r"[a-z]", password):
            raise ValidationException("Password must contain at least one lowercase letter")
            
        if not re.search(r"[0-9]", password):
            raise ValidationException("Password must contain at least one digit")
            
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            raise ValidationException("Password must contain at least one special character")

        weak_passwords = {"password12345", "123456789012", "qwertyuiopas", "heritageplatform"}
        if password.lower() in weak_passwords:
            raise ValidationException("Password is on the list of common weak passwords")

class RegisterUserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, email: str, password: str, phone: str | None = None, first_name: str | None = None, last_name: str | None = None, display_name: str | None = None) -> User:
        # 1. Validate password strength
        PasswordValidationService.validate(password)

        # 2. Check if email is unique
        email_query = await self.db.execute(select(User).where(User.email == email.lower()))
        if email_query.scalars().first():
            raise ValidationException("A user with this email address already exists")

        # 3. Check if phone is unique (if provided)
        if phone:
            phone_query = await self.db.execute(select(User).where(User.phone == phone))
            if phone_query.scalars().first():
                raise ValidationException("A user with this phone number already exists")

        # 4. Hash password and build User
        hashed_pwd = hash_password(password)
        new_user = User(
            id=uuid.uuid4(),
            email=email.lower(),
            phone=phone,
            password_hash=hashed_pwd,
            first_name=first_name,
            last_name=last_name,
            display_name=display_name or (f"{first_name or ''} {last_name or ''}".strip() or email.split("@")[0]),
            status="active", # Default to active for immediate utility
            email_verified=False,
            phone_verified=False
        )

        # 5. Assign default role "Visitor"
        role_query = await self.db.execute(select(Role).where(Role.name == "Visitor"))
        visitor_role = role_query.scalars().first()
        if not visitor_role:
            raise NotFoundException("System Visitor role has not been seeded")
        new_user.roles.append(visitor_role)

        self.db.add(new_user)

        # 6. Audit event
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=new_user.email,
            event="user_registered",
            metadata_json={"user_id": str(new_user.id)}
        )
        self.db.add(audit_evt)
        
        await self.db.commit()
        await self.db.refresh(new_user)
        return new_user

class LoginService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def login(self, email: str, password: str) -> dict[str, Any]:
        # 1. Retrieve User
        user_query = await self.db.execute(
            select(User)
            .where(User.email == email.lower())
            .options(selectinload(User.roles).selectinload(Role.permissions))
        )
        user = user_query.scalars().first()
        if not user or user.deleted_at is not None:
            raise UnauthorizedException("Invalid email or password")

        # 2. Check User status
        if user.status != "active":
            raise UnauthorizedException(f"Your user account is {user.status}")

        # 3. Check email verification
        if not user.email_verified:
            raise UnauthorizedException("Email not verified. Please verify your email before logging in.")

        # 4. Verify password
        if not verify_password(password, user.password_hash):
            raise UnauthorizedException("Invalid email or password")

        # 5. Generate tokens
        role_names = [role.name for role in user.roles]
        
        # Accumulate all permissions
        perm_names = set()
        for role in user.roles:
            for perm in role.permissions:
                perm_names.add(perm.name)

        access_token, access_jti = create_access_token(
            user_id=str(user.id),
            email=user.email,
            roles=role_names,
            permissions=list(perm_names)
        )

        refresh_token, refresh_jti = create_refresh_token(
            user_id=str(user.id),
            email=user.email
        )

        # 5. Persist Refresh Token
        family_id = str(uuid.uuid4())
        db_refresh = RefreshToken(
            id=uuid.uuid4(),
            token_id=refresh_jti,
            user_id=user.id,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
            created_at=datetime.now(timezone.utc),
            family_id=family_id,
            nonce=0
        )

        self.db.add(db_refresh)

        # 6. Update user login stats
        user.last_login_at = datetime.now(timezone.utc)
        self.db.add(user)

        # 7. Audit event
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=user.email,
            event="user_login",
            metadata_json={"user_id": str(user.id)}
        )
        self.db.add(audit_evt)

        await self.db.commit()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

class RefreshTokenService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def rotate_tokens(self, refresh_token_str: str) -> dict[str, Any]:
        # 1. Decode token
        payload = decode_token(refresh_token_str)
        if payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid token type")

        jti = payload.get("jti")
        user_id_str = payload.get("user_id")
        
        # 2. Check if token exists in DB
        db_token_query = await self.db.execute(select(RefreshToken).where(RefreshToken.token_id == jti))
        db_token = db_token_query.scalars().first()

        if not db_token:
            raise UnauthorizedException("Refresh token is invalid or does not exist", extra={"code": "TOKEN_NOT_FOUND"})

        # 3. Check for reuse (revocation status check)
        if db_token.revoked_at is not None:
            grace_seconds = settings.TOKEN_REUSE_GRACE_SECONDS
            revoked_age = (datetime.now(timezone.utc) - db_token.revoked_at.replace(tzinfo=timezone.utc)).total_seconds()
            
            if revoked_age <= grace_seconds:
                # Grace period: allow the refresh, but alert
                audit_evt = AuditEvent(
                    id=uuid.uuid4(),
                    actor=payload.get("sub", "unknown"),
                    event="token_reuse_grace",
                    metadata_json={
                        "family_id": db_token.family_id,
                        "attempted_jti": jti,
                        "revoked_age_seconds": revoked_age
                    }
                )
                self.db.add(audit_evt)
                await self.db.commit()
            else:
                # Beyond grace period: full compromise response
                await self.db.execute(
                    update(RefreshToken)
                    .where(RefreshToken.family_id == db_token.family_id)
                    .values(revoked_at=datetime.now(timezone.utc))
                )
                audit_evt = AuditEvent(
                    id=uuid.uuid4(),
                    actor=payload.get("sub", "unknown"),
                    event="token_reuse_compromise",
                    metadata_json={"family_id": db_token.family_id, "attempted_jti": jti}
                )
                self.db.add(audit_evt)
                await self.db.commit()
                raise UnauthorizedException(
                    "Token reuse detected. Family session has been invalidated.",
                    extra={"code": "TOKEN_REUSE_COMPROMISE"}
                )

        # 4. Check if token is expired
        if db_token.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
            raise UnauthorizedException("Refresh token has expired", extra={"code": "TOKEN_EXPIRED"})

        # 5. Fetch User to make sure they are active
        user_query = await self.db.execute(
            select(User)
            .where(User.id == db_token.user_id)
            .options(selectinload(User.roles).selectinload(Role.permissions))
        )
        user = user_query.scalars().first()
        if not user or user.status != "active":
            raise UnauthorizedException("User session is inactive", extra={"code": "SESSION_INACTIVE"})

        # 6. Mark old token as revoked
        db_token.revoked_at = datetime.now(timezone.utc)
        self.db.add(db_token)

        # 7. Generate new tokens
        role_names = [role.name for role in user.roles]
        perm_names = set()
        for role in user.roles:
            for perm in role.permissions:
                perm_names.add(perm.name)

        new_access_token, new_access_jti = create_access_token(
            user_id=str(user.id),
            email=user.email,
            roles=role_names,
            permissions=list(perm_names)
        )

        new_refresh_token, new_refresh_jti = create_refresh_token(
            user_id=str(user.id),
            email=user.email
        )

        # 8. Store new Refresh Token in the database under the same family
        new_db_refresh = RefreshToken(
            id=uuid.uuid4(),
            token_id=new_refresh_jti,
            user_id=user.id,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
            created_at=datetime.now(timezone.utc),
            family_id=db_token.family_id,
            nonce=db_token.nonce + 1
        )
        self.db.add(new_db_refresh)

        # 9. Audit event
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=user.email,
            event="token_refreshed",
            metadata_json={"user_id": str(user.id), "family_id": db_token.family_id}
        )
        self.db.add(audit_evt)

        await self.db.commit()

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }

class LogoutService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def logout(self, refresh_token_str: str) -> None:
        try:
            payload = decode_token(refresh_token_str)
        except Exception:
            raise UnauthorizedException("Invalid refresh token")

        jti = payload.get("jti")
        
        # Revoke the specific token and its family to fully invalidate the session
        db_token_query = await self.db.execute(select(RefreshToken).where(RefreshToken.token_id == jti))
        db_token = db_token_query.scalars().first()

        if db_token:
            # Revoke entire token family
            await self.db.execute(
                update(RefreshToken)
                .where(RefreshToken.family_id == db_token.family_id)
                .values(revoked_at=datetime.now(timezone.utc))
            )
            
            audit_evt = AuditEvent(
                id=uuid.uuid4(),
                actor=payload.get("sub", "unknown"),
                event="user_logout",
                metadata_json={"family_id": db_token.family_id}
            )
            self.db.add(audit_evt)
            await self.db.commit()
