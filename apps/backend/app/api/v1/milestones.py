from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import List

from app.core.database import get_db
from app.core.config import settings
from app.api.dependencies import get_current_user
from app.models.auth import User
from app.schemas.milestone import (
    MilestoneDefinitionResponse,
    UserMilestoneResponse,
    MilestoneProgressResponse,
    MilestoneProgressListResponse,
)
from app.services.milestone import MilestoneService
from app.core.exceptions import ValidationException

router = APIRouter(prefix="/milestones", tags=["Milestones & Progress"])


@router.get("", response_model=list[MilestoneDefinitionResponse])
async def list_milestones(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = MilestoneService(db)
    definitions = await service.get_all_definitions()
    return [MilestoneDefinitionResponse.model_validate(d) for d in definitions]


@router.get("/progress", response_model=MilestoneProgressListResponse)
async def get_progress(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = MilestoneService(db)
    definitions = await service.get_all_definitions()
    achieved = await service.get_user_achievements(current_user.id)
    progress = await service.get_user_progress(current_user.id)

    return MilestoneProgressListResponse(
        milestones=[MilestoneDefinitionResponse.model_validate(d) for d in definitions],
        achieved=[UserMilestoneResponse.model_validate(a) for a in achieved],
        progress=[MilestoneProgressResponse.model_validate(p) for p in progress],
        total_achieved=len(achieved),
        total_milestones=len(definitions),
    )


@router.post("/check", status_code=status.HTTP_200_OK)
async def check_milestones(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not settings.MILESTONE_ENABLED:
        raise ValidationException("Milestone tracking is not enabled on this instance")
    service = MilestoneService(db)
    new_achievements = await service.check_and_award(current_user.id)
    return {
        "new_achievements": len(new_achievements),
        "achievement_ids": [str(a.id) for a in new_achievements],
    }
