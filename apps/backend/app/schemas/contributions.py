from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Any

class ContributionCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    change_summary: Optional[str] = Field(None, max_length=255)
    payload: dict[str, Any]
    heritage_asset_id: Optional[UUID] = None

class ContributionUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    change_summary: Optional[str] = None
    payload: Optional[dict[str, Any]] = None

class ReviewCreate(BaseModel):
    # decision: approve, reject, changes_requested
    decision: str
    comments: str = Field(..., min_length=1)
    confidence_score: float = Field(1.0, ge=0.0, le=1.0)

class VerificationCreate(BaseModel):
    # verification_type: historical_accuracy, location_accuracy, cultural_accuracy
    verification_type: str
    verification_notes: Optional[str] = None
    # verification_status: verified, rejected, pending
    verification_status: str = "pending"

class ContributionResponse(BaseModel):
    id: UUID
    heritage_asset_id: Optional[UUID] = None
    contributor_id: UUID
    title: str
    description: Optional[str] = None
    change_summary: Optional[str] = None
    payload: dict[str, Any]
    status: str
    submitted_at: Optional[datetime] = None
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ReviewResponse(BaseModel):
    id: UUID
    contribution_id: UUID
    reviewer_id: UUID
    decision: str
    comments: str
    confidence_score: float
    reviewed_at: datetime

    class Config:
        from_attributes = True

class VerificationResponse(BaseModel):
    id: UUID
    contribution_id: UUID
    verifier_id: UUID
    verification_type: str
    verification_notes: Optional[str] = None
    verification_status: str
    verified_at: datetime

    class Config:
        from_attributes = True
