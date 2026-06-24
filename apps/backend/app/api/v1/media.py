from fastapi import APIRouter, Depends, status, Response, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from datetime import datetime, timezone
from typing import Optional, List

from app.core.database import get_db, AsyncSessionLocal
from app.schemas.media import (
    MediaCreate,
    MediaResponse,
    MediaLinkRequest,
    UploadUrlResponse,
    DownloadUrlResponse
)
from app.services.media import (
    CreateMediaService,
    GenerateUploadUrlService,
    GenerateDownloadUrlService,
    MediaLinkingService,
    MediaWorker,
    PermanentDeleteService
)
from app.repositories.media import MediaRepository
from app.api.dependencies import (
    require_permission,
    require_permission_for_media_type,
    get_current_user,
    require_hard_delete_permission,
    get_user_permissions,
)
from app.models.auth import User
from app.core.exceptions import NotFoundException, ValidationException, ForbiddenException
from app.core.config import settings
from app.services.authorization import AuthorizationService

router = APIRouter(tags=["Media Management"])

MEDIA_TYPE_PERMISSION_MAP = {
    "image": "media.create.image",
    "document": "media.create.document",
    "audio": "media.create.audio",
    "video": "media.create.video",
    "model_3d": "media.create.model_3d",
}

@router.post("/media/upload-url", response_model=UploadUrlResponse, status_code=status.HTTP_201_CREATED)
async def request_upload_url(
    payload: MediaCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission_for_media_type("media.create"))
) -> UploadUrlResponse:
    # Check granular media-type-specific permission
    user_perms = get_user_permissions(current_user)
    granular_perm = MEDIA_TYPE_PERMISSION_MAP.get(payload.media_type)
    if granular_perm and not AuthorizationService.has_permission(user_perms, granular_perm):
        raise ForbiddenException(
            f"Your role does not have permission to upload {payload.media_type} files. "
            f"Required: '{granular_perm}'"
        )
    create_service = CreateMediaService(db)
    asset = await create_service.create_media_asset(
        title=payload.title,
        description=payload.description,
        media_type=payload.media_type,
        mime_type=payload.mime_type,
        file_size=payload.file_size,
        filename=payload.filename,
        uploaded_by=current_user.id,
        actor_email=current_user.email
    )
    
    url_generator = GenerateUploadUrlService()
    upload_url = await url_generator.get_url(asset, current_user.email, db)
    
    return UploadUrlResponse(
        media_id=asset.id,
        upload_url=upload_url,
        media_code=asset.media_code,
        storage_key=asset.storage_key
    )

@router.post("/media/{id}/upload-complete", response_model=MediaResponse, status_code=status.HTTP_200_OK)
async def upload_complete(
    id: UUID,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission_for_media_type("media.create"))
) -> MediaResponse:
    repo = MediaRepository(db)
    asset = await repo.get_by_id(id)
    if not asset:
        raise NotFoundException("Media asset not found")
        
    if asset.uploaded_by != current_user.id:
        raise ForbiddenException("Action denied: You can only complete your own uploads")
        
    if asset.status != "pending_upload":
        raise ValidationException("Media asset has already completed upload or is in another status state")

    # Verify granular media-type permission matches the asset
    user_perms = get_user_permissions(current_user)
    granular_perm = MEDIA_TYPE_PERMISSION_MAP.get(asset.media_type)
    if granular_perm and not AuthorizationService.has_permission(user_perms, granular_perm):
        raise ForbiddenException(f"Your role lacks the required permission for {asset.media_type} files: '{granular_perm}'")
        
    # Transition -> uploaded
    asset.status = "uploaded"
    asset.updated_at = datetime.now(timezone.utc)
    db.add(asset)
    
    # Audit Event
    import uuid
    from app.models.auth import AuditEvent
    audit_evt = AuditEvent(
        id=uuid.uuid4(),
        actor=current_user.email,
        event="upload_completed",
        metadata_json={"media_id": str(asset.id)}
    )
    db.add(audit_evt)
    await db.commit()
    
    # Record milestone progress for upload
    try:
        if settings.MILESTONE_ENABLED:
            from app.services.milestone import MilestoneService
            milestone_svc = MilestoneService(db)
            await milestone_svc.record_action(current_user.id, "media_upload")
    except Exception:
        pass
    
    # Spawn background task pipeline
    background_tasks.add_task(MediaWorker.run_processing_pipeline, asset.id, AsyncSessionLocal)
    
    return MediaResponse.model_validate(asset)

@router.get("/media/{id}", response_model=MediaResponse, status_code=status.HTTP_200_OK)
async def get_media_asset(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("media.read"))
) -> MediaResponse:
    repo = MediaRepository(db)
    asset = await repo.get_by_id(id)
    if not asset:
        raise NotFoundException("Media asset not found")
    return MediaResponse.model_validate(asset)

@router.delete("/media/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_media_asset(
    id: UUID,
    permanent: bool = False,
    reason: str = "",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("media.delete"))
) -> Response:
    repo = MediaRepository(db)
    asset = await repo.get_by_id(id)
    if not asset:
        raise NotFoundException("Media asset not found")

    # Check for linked heritage entries before allowing deletion
    if asset.relationships:
        linked_heritage = any(r.linked_type == "heritage_asset" for r in asset.relationships)
        if linked_heritage and permanent:
            user_perms = get_user_permissions(current_user)
            if not AuthorizationService.has_permission(user_perms, "media.delete.verified"):
                raise ForbiddenException(
                    "This media is linked to a heritage asset. "
                    "Hard deletion requires 'media.delete.verified' permission."
                )

    if permanent:
        if not settings.HARD_DELETE_ENABLED:
            raise ValidationException("Hard delete is not enabled on this instance")
        svc = PermanentDeleteService(db)
        await svc.delete_permanently(asset.id, current_user.email, reason)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    # Soft delete
    asset.deleted_at = datetime.now(timezone.utc)
    asset.updated_at = datetime.now(timezone.utc)
    db.add(asset)
    
    # Audit
    import uuid
    from app.models.auth import AuditEvent
    audit_evt = AuditEvent(
        id=uuid.uuid4(),
        actor=current_user.email,
        event="media_deleted",
        metadata_json={"media_id": str(asset.id), "reason": reason}
    )
    db.add(audit_evt)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/admin/media/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_media_asset(
    id: UUID,
    reason: str = "",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hard_delete_permission),
) -> Response:
    repo = MediaRepository(db)
    asset = await repo.get_by_id(id)
    if not asset:
        raise NotFoundException("Media asset not found")

    svc = PermanentDeleteService(db)
    await svc.delete_permanently(asset.id, current_user.email, reason)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.get("/media/{id}/download-url", response_model=DownloadUrlResponse, status_code=status.HTTP_200_OK)
async def get_download_url(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("media.read"))
) -> DownloadUrlResponse:
    repo = MediaRepository(db)
    asset = await repo.get_by_id(id)
    if not asset:
        raise NotFoundException("Media asset not found")
        
    generator = GenerateDownloadUrlService()
    url = await generator.get_url(asset, current_user.email, db)
    return DownloadUrlResponse(media_id=asset.id, download_url=url)

@router.post("/media/{id}/link", status_code=status.HTTP_201_CREATED)
async def link_media_asset(
    id: UUID,
    payload: MediaLinkRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("media.update"))
) -> dict:
    service = MediaLinkingService(db)
    await service.link_media(
        media_id=id,
        linked_type=payload.linked_type,
        linked_id=payload.linked_id,
        actor_email=current_user.email
    )
    return {"status": "linked"}

@router.delete("/media/{id}/link", status_code=status.HTTP_200_OK)
async def unlink_media_asset(
    id: UUID,
    payload: MediaLinkRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("media.update"))
) -> dict:
    service = MediaLinkingService(db)
    await service.unlink_media(
        media_id=id,
        linked_type=payload.linked_type,
        linked_id=payload.linked_id,
        actor_email=current_user.email
    )
    return {"status": "unlinked"}
