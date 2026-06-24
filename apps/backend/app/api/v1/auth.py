from fastapi import APIRouter, Depends, status, Response, Request
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.auth import (
    UserRegisterInput,
    UserRegisterResponse,
    UserLoginInput,
    TokenResponse,
    TokenRefreshInput,
    UserProfileResponse
)
from app.services.auth import (
    RegisterUserService,
    LoginService,
    RefreshTokenService,
    LogoutService
)
from app.api.dependencies import get_current_user
from app.models.auth import User
from app.models.family import FamilyMember, FamilyRecipe, FamilyMigration
from app.core.rate_limiter import rate_limit
from app.core.exceptions import UnauthorizedException

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserRegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: UserRegisterInput,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> UserRegisterResponse:
    await rate_limit(request, "register", max_requests=5, window_seconds=3600)
    service = RegisterUserService(db)
    user = await service.register(
        email=payload.email,
        password=payload.password,
        phone=payload.phone,
        first_name=payload.first_name,
        last_name=payload.last_name,
        display_name=payload.display_name
    )
    return UserRegisterResponse.model_validate(user)

@router.post("/login", status_code=status.HTTP_200_OK)
async def login(
    payload: UserLoginInput,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db)
) -> dict:
    await rate_limit(request, "login", max_requests=10, window_seconds=300)
    service = LoginService(db)
    tokens = await service.login(email=payload.email, password=payload.password)
    from app.core.config import settings
    is_production = settings.APP_ENV == "production"
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        httponly=True,
        secure=is_production,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True,
        secure=is_production,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path="/api/v1/auth/refresh"
    )
    return {"token_type": "bearer", "message": "Login successful"}

@router.post("/refresh", status_code=status.HTTP_200_OK)
async def refresh(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db)
) -> dict:
    await rate_limit(request, "refresh", max_requests=10, window_seconds=60)
    refresh_token_str = request.cookies.get("refresh_token")
    if not refresh_token_str:
        raise UnauthorizedException("Missing refresh token")
    service = RefreshTokenService(db)
    try:
        tokens = await service.rotate_tokens(refresh_token_str=refresh_token_str)
        from app.core.config import settings
        is_production = settings.APP_ENV == "production"
        response.set_cookie(
            key="access_token",
            value=tokens["access_token"],
            httponly=True,
            secure=is_production,
            samesite="lax",
            max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
        response.set_cookie(
            key="refresh_token",
            value=tokens["refresh_token"],
            httponly=True,
            secure=is_production,
            samesite="lax",
            max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
            path="/api/v1/auth/refresh"
        )
        return {"token_type": "bearer", "message": "Token refreshed"}
    except UnauthorizedException as e:
        raise e


@router.get("/refresh/status", status_code=status.HTTP_200_OK)
async def refresh_status(
    current_user: User = Depends(get_current_user)
) -> dict:
    return {
        "user_id": str(current_user.id),
        "email": current_user.email,
        "status": current_user.status,
    }


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db)
) -> dict:
    refresh_token_str = request.cookies.get("refresh_token")
    if refresh_token_str:
        service = LogoutService(db)
        await service.logout(refresh_token_str=refresh_token_str)
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/api/v1/auth/refresh")
    return {"message": "Logged out"}

@router.get("/me", response_model=UserProfileResponse, status_code=status.HTTP_200_OK)
async def get_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> UserProfileResponse:
    roles = [role.name for role in current_user.roles]
    permissions = set()
    for role in current_user.roles:
        for perm in role.permissions:
            permissions.add(perm.name)

    family_ids_q = await db.execute(
        select(FamilyMember.family_id).where(FamilyMember.user_id == current_user.id)
    )
    family_ids = [row[0] for row in family_ids_q.all()]

    recipe_count = 0
    migration_count = 0
    if family_ids:
        r_q = await db.execute(
            select(func.count(FamilyRecipe.id)).where(FamilyRecipe.family_id.in_(family_ids))
        )
        recipe_count = r_q.scalar() or 0
        m_q = await db.execute(
            select(func.count(FamilyMigration.id)).where(FamilyMigration.family_id.in_(family_ids))
        )
        migration_count = m_q.scalar() or 0
            
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        phone=current_user.phone,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        display_name=current_user.display_name,
        status=current_user.status,
        roles=roles,
        permissions=list(permissions),
        recipe_count=recipe_count,
        migration_count=migration_count,
        onboarding_completed=current_user.onboarding_completed,
        active_family_id=str(current_user.active_family_id) if current_user.active_family_id else None,
        linked_person_id=str(current_user.linked_person_id) if current_user.linked_person_id else None,
    )
