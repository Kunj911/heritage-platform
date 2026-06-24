import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field
from typing import Optional

from app.core.database import get_db
from app.core.exceptions import ValidationException
from app.api.dependencies import get_current_user
from app.models.auth import User
from app.services.onboarding import OnboardingService

router = APIRouter(prefix="/api/v1/onboarding", tags=["onboarding"])


class CreateFamilyRequest(BaseModel):
    family_name: str = Field(..., min_length=1, max_length=255)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: Optional[str] = None
    gender: str = "other"
    birth_year: Optional[int] = None
    origin_culture: Optional[str] = None
    primary_language: Optional[str] = None


class JoinFamilyRequest(BaseModel):
    family_id: str
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: Optional[str] = None
    gender: str = "other"
    birth_year: Optional[int] = None
    relationship_to_head: str = "member"


class FamilySearchResult(BaseModel):
    id: str
    name: str
    origin_culture: Optional[str] = None
    primary_language: Optional[str] = None
    member_count: int = 0


@router.post("/create-family", status_code=status.HTTP_201_CREATED)
async def create_family(
    request: CreateFamilyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = OnboardingService(db)
    result = await service.create_family_and_profile(
        user=current_user,
        family_name=request.family_name,
        first_name=request.first_name,
        last_name=request.last_name,
        gender=request.gender,
        birth_year=request.birth_year,
        origin_culture=request.origin_culture,
        primary_language=request.primary_language,
    )
    return result


@router.post("/join-family", status_code=status.HTTP_201_CREATED)
async def join_family(
    request: JoinFamilyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = OnboardingService(db)
    result = await service.join_family(
        user=current_user,
        family_id=request.family_id,
        first_name=request.first_name,
        last_name=request.last_name,
        gender=request.gender,
        birth_year=request.birth_year,
        relationship_to_head=request.relationship_to_head,
    )
    return result


@router.get("/status")
async def get_onboarding_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = OnboardingService(db)
    return await service.get_onboarding_status(current_user)


@router.get("/search-families")
async def search_families(
    q: str,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = OnboardingService(db)
    results = await service.search_families(q, limit)
    return {"results": results}
