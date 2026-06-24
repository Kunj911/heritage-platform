from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional


class RelationshipPathStep(BaseModel):
    person_id: UUID
    full_name: str
    gender: str
    relationship_to_viewer: str


class RelationshipPathResponse(BaseModel):
    viewer_id: UUID
    target_id: UUID
    target_name: str
    target_photo_url: Optional[str] = None
    relationship_label: str
    relationship_type: str
    generation_difference: int
    blood_relation: bool
    maternal_side: Optional[bool] = None
    via_spouse: bool = False
    path: list[RelationshipPathStep]


class RelationshipCategory(BaseModel):
    name: str
    label: str
    persons: list[dict]


class RelationshipFiltersResponse(BaseModel):
    relationship_filters: list[dict]


class RelationshipDrawerPerson(BaseModel):
    id: UUID
    full_name: str
    photo_url: Optional[str] = None
    relationship_label: str
    relationship_type: str
    generation_difference: int
    branch_name: Optional[str] = None
    living_status: bool = True


class RelationshipDrawerContent(BaseModel):
    story_count: int = 0
    recipe_count: int = 0
    migration_count: int = 0


class RelationshipDrawerResponse(BaseModel):
    person: RelationshipDrawerPerson
    path: list[RelationshipPathStep]
    content: RelationshipDrawerContent
