import uuid
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel


class MilestoneDefinitionResponse(BaseModel):
    id: uuid.UUID
    code: str
    name: str
    description: Optional[str] = None
    category: str
    criteria: dict[str, Any]
    reward_badge: Optional[str] = None
    icon_url: Optional[str] = None
    sort_order: int = 0

    model_config = {"from_attributes": True}


class UserMilestoneResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    milestone_id: uuid.UUID
    achieved_at: datetime
    progress_pct: float
    milestone: Optional[MilestoneDefinitionResponse] = None

    model_config = {"from_attributes": True}


class MilestoneProgressResponse(BaseModel):
    action_type: str
    count: int
    last_updated: datetime

    model_config = {"from_attributes": True}


class MilestoneProgressListResponse(BaseModel):
    milestones: list[MilestoneDefinitionResponse]
    achieved: list[UserMilestoneResponse]
    progress: list[MilestoneProgressResponse]
    total_achieved: int
    total_milestones: int
