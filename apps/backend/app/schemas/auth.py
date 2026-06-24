from pydantic import BaseModel, Field, field_validator
from uuid import UUID
from datetime import datetime
from typing import Optional, Any
import re

class UserRegisterInput(BaseModel):
    email: str
    phone: Optional[str] = None
    password: str = Field(..., min_length=12)
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: Optional[str] = None

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        email_regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        if not re.match(email_regex, v):
            raise ValueError("Invalid email format")
        return v.lower()

class UserRegisterResponse(BaseModel):
    id: UUID
    email: str
    phone: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class UserLoginInput(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        return v.lower()

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenRefreshInput(BaseModel):
    refresh_token: str

class UserProfileResponse(BaseModel):
    id: UUID
    email: str
    phone: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: Optional[str] = None
    status: str
    roles: list[str]
    permissions: list[str]
    recipe_count: int = 0
    migration_count: int = 0
    onboarding_completed: bool = False
    active_family_id: Optional[str] = None
    linked_person_id: Optional[str] = None

    class Config:
        from_attributes = True
