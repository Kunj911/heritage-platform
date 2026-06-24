from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional

class MediaCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    # media_type: image, audio, video, document, model_3d
    media_type: str
    mime_type: str
    file_size: int = Field(..., gt=0)
    filename: str = Field(..., min_length=1)

class MediaResponse(BaseModel):
    id: UUID
    media_code: str
    title: str
    description: Optional[str] = None
    media_type: str
    mime_type: str
    file_size: int
    storage_key: str
    storage_bucket: str
    storage_provider: str
    checksum: Optional[str] = None
    status: str
    uploaded_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class MediaLinkRequest(BaseModel):
    # linked_type: heritage_asset, contribution, etc.
    linked_type: str
    linked_id: UUID

class UploadUrlResponse(BaseModel):
    media_id: UUID
    upload_url: str
    media_code: str
    storage_key: str

class DownloadUrlResponse(BaseModel):
    media_id: UUID
    download_url: str
