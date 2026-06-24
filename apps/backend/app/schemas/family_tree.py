from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime, date
from typing import Optional

from app.models.family_tree import Gender, ParentRelationshipType, MarriageStatus


class PersonCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    middle_name: Optional[str] = None
    last_name: Optional[str] = None
    nickname: Optional[str] = None
    gender: Gender
    date_of_birth: Optional[date] = None
    date_of_death: Optional[date] = None
    living_status: bool = True
    birth_year: Optional[int] = None
    death_year: Optional[int] = None
    birth_place: Optional[str] = None
    death_place: Optional[str] = None
    native_village: Optional[str] = None
    photo_url: Optional[str] = None
    biography: Optional[str] = None


class PersonUpdate(BaseModel):
    first_name: Optional[str] = None
    middle_name: Optional[str] = None
    last_name: Optional[str] = None
    nickname: Optional[str] = None
    gender: Optional[Gender] = None
    date_of_birth: Optional[date] = None
    date_of_death: Optional[date] = None
    living_status: Optional[bool] = None
    birth_year: Optional[int] = None
    death_year: Optional[int] = None
    birth_place: Optional[str] = None
    death_place: Optional[str] = None
    native_village: Optional[str] = None
    photo_url: Optional[str] = None
    biography: Optional[str] = None


class PersonResponse(BaseModel):
    id: UUID
    family_id: UUID
    user_id: Optional[UUID] = None
    first_name: str
    middle_name: Optional[str] = None
    last_name: Optional[str] = None
    nickname: Optional[str] = None
    gender: Gender
    date_of_birth: Optional[date] = None
    date_of_death: Optional[date] = None
    living_status: bool = True
    birth_year: Optional[int] = None
    death_year: Optional[int] = None
    birth_place: Optional[str] = None
    death_place: Optional[str] = None
    native_village: Optional[str] = None
    photo_url: Optional[str] = None
    biography: Optional[str] = None
    generation_level: Optional[int] = None
    branch_name: Optional[str] = None
    relationship_to_viewer: Optional[str] = None
    relationship_type: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RelationshipCreate(BaseModel):
    parent_id: UUID
    child_id: UUID
    relationship_type: ParentRelationshipType = ParentRelationshipType.BIOLOGICAL


class RelationshipResponse(BaseModel):
    id: UUID
    parent_id: UUID
    child_id: UUID
    relationship_type: ParentRelationshipType
    created_at: datetime

    class Config:
        from_attributes = True


class MarriageCreate(BaseModel):
    spouse_1_id: UUID
    spouse_2_id: UUID
    marriage_date: Optional[date] = None
    divorce_date: Optional[date] = None
    status: MarriageStatus = MarriageStatus.ACTIVE


class MarriageUpdate(BaseModel):
    status: Optional[MarriageStatus] = None
    divorce_date: Optional[date] = None


class MarriageResponse(BaseModel):
    id: UUID
    spouse_1_id: UUID
    spouse_2_id: UUID
    marriage_date: Optional[date] = None
    divorce_date: Optional[date] = None
    status: MarriageStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PersonDetailResponse(PersonResponse):
    parents: list[RelationshipResponse] = []
    children: list[RelationshipResponse] = []
    marriages: list[MarriageResponse] = []

    class Config:
        from_attributes = True


class InferredRelationship(BaseModel):
    person_id: UUID
    full_name: str
    relationship_label: str
    relationship_type: str = ""
    gender: Gender
    generation_level: Optional[int] = None
    photo_url: Optional[str] = None


class FamilyTreeData(BaseModel):
    persons: list[PersonResponse]
    relationships: list[RelationshipResponse]
    marriages: list[MarriageResponse]


class RelationshipResultResponse(BaseModel):
    relationship: str
    relationship_type: str
    path_length: int
    blood_relation: bool
    maternal_side: Optional[bool] = None
    generation_difference: int
    via_spouse: bool = False


class FamilyBranchCreate(BaseModel):
    branch_name: str = Field(..., min_length=1, max_length=255)


class FamilyBranchResponse(BaseModel):
    id: UUID
    family_id: UUID
    branch_name: str
    created_at: datetime

    class Config:
        from_attributes = True
