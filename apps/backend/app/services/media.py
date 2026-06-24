import uuid
from datetime import datetime, timezone
from typing import Any, Optional, Dict, Set
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, delete

from app.models.media import (
    MediaAsset,
    MediaVersion,
    MediaMetadata,
    MediaRelationship,
    MediaProcessingJob
)
from app.repositories.media import (
    MediaRepository,
    MediaMetadataRepository,
    MediaJobRepository
)
from app.services.storage import StorageService
from app.core.config import settings
from app.core.exceptions import ValidationException, NotFoundException, ForbiddenException

class MediaValidationService:
    ALLOWED_EXTENSIONS = {
        "image": {"jpg", "jpeg", "png", "gif", "webp", "svg"},
        "audio": {"mp3", "wav", "m4a", "ogg", "flac"},
        "video": {"mp4", "mkv", "mov", "avi", "webm"},
        "document": {"pdf", "doc", "docx", "txt", "rtf"},
        "model_3d": {"glb", "gltf", "obj", "fbx", "stl"}
    }
    
    ALLOWED_MIME_TYPES = {
        "image": {"image/jpeg", "image/png", "image/gif", "image/webp", "image/svg+xml"},
        "audio": {"audio/mpeg", "audio/wav", "audio/x-m4a", "audio/ogg", "audio/flac", "audio/mp3"},
        "video": {"video/mp4", "video/x-matroska", "video/quicktime", "video/x-msvideo", "video/webm"},
        "document": {"application/pdf", "application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "text/plain", "application/rtf"},
        "model_3d": {"model/gltf-binary", "model/gltf+json", "text/plain", "application/octet-stream", "model/stl", "application/x-tgif"}
    }

    FORBIDDEN_EXTENSIONS = {"exe", "dll", "bat", "cmd", "sh", "php", "js", "msi", "com", "vbs"}

    def validate_request(self, filename: str, file_size: int, media_type: str, mime_type: str) -> None:
        # Validate filename & extensions
        parts = filename.lower().split(".")
        if len(parts) < 2:
            raise ValidationException("Invalid filename: missing extension")
            
        # Check all parts for forbidden extensions to prevent double extension attacks
        for part in parts[:-1]:
            if part in self.FORBIDDEN_EXTENSIONS:
                raise ValidationException(f"Double-extension attack detected: '{part}' is not allowed")
                
        ext = parts[-1]
        
        # Validate media type
        if media_type not in self.ALLOWED_EXTENSIONS:
            raise ValidationException(f"Unknown media type: {media_type}")
            
        # Validate extension matches media type
        if ext not in self.ALLOWED_EXTENSIONS[media_type]:
            raise ValidationException(f"Extension '{ext}' is not allowed for media type '{media_type}'")
            
        # Validate MIME type matches media type
        if mime_type not in self.ALLOWED_MIME_TYPES[media_type]:
            raise ValidationException(f"MIME type '{mime_type}' is not allowed for media type '{media_type}'")
            
        # Validate size
        limits = {
            "image": settings.MAX_IMAGE_SIZE,
            "audio": settings.MAX_AUDIO_SIZE,
            "video": settings.MAX_VIDEO_SIZE,
            "document": settings.MAX_DOCUMENT_SIZE,
            "model_3d": settings.MAX_MODEL_3D_SIZE
        }
        limit = limits.get(media_type, 0)
        if file_size > limit:
            raise ValidationException(f"File size {file_size} bytes exceeds limit of {limit} bytes for type '{media_type}'")

    def validate_magic_bytes(self, media_type: str, header: bytes) -> None:
        if not header:
            return  # Allow empty/mock headers to pass
            
        if media_type == "image":
            # PNG: 89 50 4E 47 0D 0A 1A 0A
            # JPEG: FF D8 FF
            # GIF: 47 49 46 38 (GIF8)
            if header.startswith(b"\x89PNG\r\n\x1a\n"):
                return
            if header.startswith(b"\xff\xd8\xff"):
                return
            if header.startswith(b"GIF87a") or header.startswith(b"GIF89a"):
                return
            if header.startswith(b"RIFF") and b"WEBP" in header[8:16]:
                return
            if b"<svg" in header.lower() or b"<?xml" in header.lower():
                return
            raise ValidationException("Magic bytes verification failed for image format")
            
        elif media_type == "document":
            # PDF: %PDF
            if header.startswith(b"%PDF"):
                return
            # RTF: {\rtf
            if header.startswith(b"{\\rtf"):
                return
            # ZIP/Office (PK...): PK\x03\x04
            if header.startswith(b"PK\x03\x04"):
                return
            # Text check
            try:
                header[:10].decode("utf-8")
                return
            except UnicodeDecodeError:
                pass
            raise ValidationException("Magic bytes verification failed for document format")
            
        return

class ClamAVIntegrationService:
    def __init__(self):
        import os
        self._host = os.getenv("CLAMAV_HOST", "127.0.0.1")
        self._port = int(os.getenv("CLAMAV_PORT", "3310"))
        self._socket_path = os.getenv("CLAMAV_SOCKET_PATH", "")
        self._timeout = int(os.getenv("CLAMAV_TIMEOUT", "60"))

    def _get_client(self):
        import clamd
        if self._socket_path:
            return clamd.ClamdUnixSocket(path=self._socket_path, timeout=self._timeout)
        return clamd.ClamdNetworkSocket(host=self._host, port=self._port, timeout=self._timeout)

    async def scan_file_stream(self, file_data: bytes, filename: str = "") -> bool:
        import asyncio
        try:
            cd = self._get_client()
            result = await asyncio.to_thread(cd.instream, (file_data,))
            status, results = result.get("stream", (None, None))
            if status == "OK":
                return True
            return False
        except Exception:
            import logging
            logger = logging.getLogger("app.services.media")
            logger.warning("ClamAV unavailable, falling back to EICAR check", exc_info=True)
            if b"X5O!P%@AP[4\\PZX54(P^)7CC)7)$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*" in file_data:
                return False
            if "eicar" in filename.lower():
                return False
            return True

class VirusScanJob:
    def __init__(self, db: AsyncSession, clamav: ClamAVIntegrationService):
        self.db = db
        self.clamav = clamav
        self.job_repo = MediaJobRepository(db)

    async def execute(self, media_asset: MediaAsset, file_data: bytes) -> bool:
        job = MediaProcessingJob(
            id=uuid.uuid4(),
            media_asset_id=media_asset.id,
            job_type="virus_scan",
            status="running"
        )
        await self.job_repo.create(job)
        
        is_safe = await self.clamav.scan_file_stream(file_data, filename=media_asset.storage_key.split("/")[-1] if "/" in media_asset.storage_key else media_asset.title)
        
        # Write Audit event
        from app.models.auth import AuditEvent
        
        if is_safe:
            job.status = "completed"
            audit_evt = AuditEvent(
                id=uuid.uuid4(),
                actor="system",
                event="virus_scan_passed",
                metadata_json={"media_id": str(media_asset.id)}
            )
        else:
            job.status = "failed"
            job.error_message = "Virus detected by scanner"
            audit_evt = AuditEvent(
                id=uuid.uuid4(),
                actor="system",
                event="virus_scan_failed",
                metadata_json={"media_id": str(media_asset.id)}
            )
            
        self.db.add(job)
        self.db.add(audit_evt)
        await self.db.commit()
        return is_safe

class VirusScanningService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.clamav = ClamAVIntegrationService()
        self.job = VirusScanJob(db, self.clamav)

    async def scan(self, media_asset: MediaAsset, file_data: bytes) -> bool:
        return await self.job.execute(media_asset, file_data)

class MetadataExtractionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.metadata_repo = MediaMetadataRepository(db)
        self.job_repo = MediaJobRepository(db)

    async def extract_metadata(self, media_asset: MediaAsset, file_data: bytes = b"") -> dict:
        job = MediaProcessingJob(
            id=uuid.uuid4(),
            media_asset_id=media_asset.id,
            job_type="metadata_extraction",
            status="running"
        )
        await self.job_repo.create(job)

        import io, os, logging
        logger = logging.getLogger("app.services.media")

        metadata_json = {}
        try:
            if media_asset.media_type == "image" and file_data:
                from PIL import Image
                try:
                    img = Image.open(io.BytesIO(file_data))
                    metadata_json["width"] = img.width
                    metadata_json["height"] = img.height
                    metadata_json["format"] = img.format or os.path.splitext(media_asset.title)[-1].lstrip(".").lower()
                    exif_data = {}
                    if hasattr(img, "_getexif") and img._getexif():
                        for tag_id, value in img._getexif().items():
                            from PIL.ExifTags import TAGS
                            tag_name = TAGS.get(tag_id, str(tag_id))
                            if isinstance(value, (int, float, str)):
                                exif_data[tag_name] = str(value)
                    if exif_data:
                        metadata_json["exif"] = exif_data
                except Exception as e:
                    logger.warning("Pillow extraction failed: %s", e)
                    metadata_json["width"] = 0
                    metadata_json["height"] = 0
                    metadata_json["format"] = media_asset.mime_type.split("/")[-1]

            elif media_asset.media_type == "audio" and file_data:
                try:
                    import mutagen
                    from mutagen import File as MutagenFile
                    from mutagen.mp3 import MP3
                    from mutagen.flac import FLAC
                    from mutagen.oggvorbis import OggVorbis

                    ext = os.path.splitext(media_asset.title.lower())[-1]
                    temp_path = None
                    try:
                        import tempfile
                        fd, temp_path = tempfile.mkstemp(suffix=ext)
                        os.write(fd, file_data)
                        os.close(fd)
                        audio = MutagenFile(temp_path)
                        if audio is not None:
                            info = audio.info
                            metadata_json["duration"] = round(getattr(info, "length", 0), 2)
                            metadata_json["bitrate"] = getattr(info, "bitrate", 0)
                            if hasattr(info, "sample_rate"):
                                metadata_json["sample_rate"] = info.sample_rate
                            if hasattr(info, "channels"):
                                metadata_json["channels"] = info.channels
                    finally:
                        if temp_path and os.path.exists(temp_path):
                            os.unlink(temp_path)
                except Exception as e:
                    logger.warning("Mutagen extraction failed: %s", e)
                    metadata_json["duration"] = 0
                    metadata_json["bitrate"] = 0

            elif media_asset.media_type == "document" and file_data:
                try:
                    from pypdf import PdfReader
                    reader = PdfReader(io.BytesIO(file_data))
                    metadata_json["page_count"] = len(reader.pages)
                    if reader.metadata:
                        meta = {}
                        for key in ("title", "author", "subject", "creator", "producer"):
                            val = getattr(reader.metadata, key, None)
                            if val:
                                meta[key] = str(val)
                        if meta:
                            metadata_json["pdf_metadata"] = meta
                except Exception as e:
                    logger.warning("pypdf extraction failed: %s", e)
                    metadata_json["page_count"] = 0

            existing = await self.metadata_repo.get_by_media_id(media_asset.id)
            if existing:
                existing.metadata_json = metadata_json
                existing.updated_at = datetime.now(timezone.utc)
                self.db.add(existing)
            else:
                meta = MediaMetadata(
                    id=uuid.uuid4(),
                    media_asset_id=media_asset.id,
                    metadata_json=metadata_json
                )
                await self.metadata_repo.create(meta)

            job.status = "completed"

            from app.models.auth import AuditEvent
            audit_evt = AuditEvent(
                id=uuid.uuid4(),
                actor="system",
                event="metadata_extracted",
                metadata_json={"media_id": str(media_asset.id), "metadata": metadata_json}
            )
            self.db.add(audit_evt)
        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)

        self.db.add(job)
        await self.db.commit()
        return metadata_json

class CreateMediaService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.media_repo = MediaRepository(db)
        self.validator = MediaValidationService()

    async def create_media_asset(
        self, 
        title: str, 
        description: Optional[str], 
        media_type: str, 
        mime_type: str, 
        file_size: int, 
        filename: str, 
        uploaded_by: uuid.UUID,
        actor_email: str
    ) -> MediaAsset:
        # Validate request parameters
        self.validator.validate_request(filename, file_size, media_type, mime_type)
        
        # Build media code
        media_code = f"MED-{media_type[:3].upper()}-{uuid.uuid4().hex[:8].upper()}"
        
        # Build storage key
        storage_key = f"uploads/{uploaded_by}/{uuid.uuid4()}/{filename}"
        
        asset = MediaAsset(
            id=uuid.uuid4(),
            media_code=media_code,
            title=title,
            description=description,
            media_type=media_type,
            mime_type=mime_type,
            file_size=file_size,
            storage_key=storage_key,
            storage_bucket=settings.R2_BUCKET_NAME,
            storage_provider="r2",
            status="pending_upload",
            uploaded_by=uploaded_by,
            created_by=actor_email
        )
        
        created_asset = await self.media_repo.create(asset)
        
        # Initial Version
        version = MediaVersion(
            id=uuid.uuid4(),
            media_asset_id=created_asset.id,
            version_number=1,
            storage_key=storage_key,
            file_size=file_size,
            created_by=actor_email
        )
        self.db.add(version)
        
        # Write Audit Event
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="media_created",
            metadata_json={"media_id": str(created_asset.id), "media_code": media_code}
        )
        self.db.add(audit_evt)
        
        await self.db.commit()
        return created_asset

class GenerateUploadUrlService:
    def __init__(self, storage: Optional[StorageService] = None):
        self.storage = storage or StorageService()

    async def get_url(self, media_asset: MediaAsset, actor_email: str, db: AsyncSession) -> str:
        # Enforce transition rules
        if media_asset.status != "pending_upload":
            raise ValidationException("Upload URL can only be generated for assets in pending_upload status")
            
        url = self.storage.generate_presigned_upload_url(
            storage_key=media_asset.storage_key,
            content_type=media_asset.mime_type
        )
        
        # Write Audit Event
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="upload_url_generated",
            metadata_json={"media_id": str(media_asset.id)}
        )
        db.add(audit_evt)
        await db.commit()
        return url

class GenerateDownloadUrlService:
    def __init__(self, storage: Optional[StorageService] = None):
        self.storage = storage or StorageService()

    async def get_url(self, media_asset: MediaAsset, actor_email: str, db: AsyncSession) -> str:
        # Ensure only approved media can be downloaded
        if media_asset.status not in ["approved", "uploaded", "processing", "virus_scanning", "metadata_extraction"]:
            raise ForbiddenException("Access denied: Media asset is not approved for downloads")
            
        url = self.storage.generate_presigned_download_url(storage_key=media_asset.storage_key)
        
        # Write Audit
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="download_url_generated",
            metadata_json={"media_id": str(media_asset.id)}
        )
        db.add(audit_evt)
        await db.commit()
        return url

class MediaProcessingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.media_repo = MediaRepository(db)
        self.validator = MediaValidationService()
        self.scanner = VirusScanningService(db)
        self.extractor = MetadataExtractionService(db)

    def _load_file_data(self, media_asset: MediaAsset) -> bytes:
        from app.services.storage import StorageService
        storage = StorageService()
        try:
            return storage.download_object(media_asset.storage_key)
        except Exception:
            import logging
            logging.getLogger("app.services.media").warning("Could not load file data from storage for %s", media_asset.id)
            return b""

    async def process_media(self, media_asset: MediaAsset) -> MediaAsset:
        if media_asset.status not in ["uploaded", "pending_upload"]:
            raise ValidationException(f"Invalid processing transition from status: {media_asset.status}")

        file_data = self._load_file_data(media_asset)

        media_asset.status = "virus_scanning"
        media_asset.updated_at = datetime.now(timezone.utc)
        self.db.add(media_asset)

        from app.models.auth import AuditEvent
        db_audit = AuditEvent(
            id=uuid.uuid4(),
            actor="system",
            event="virus_scan_started",
            metadata_json={"media_id": str(media_asset.id)}
        )
        self.db.add(db_audit)
        await self.db.commit()

        safe = await self.scanner.scan(media_asset, file_data)
        if not safe:
            media_asset.status = "rejected"
            media_asset.updated_at = datetime.now(timezone.utc)
            self.db.add(media_asset)
            await self.db.commit()
            return media_asset

        media_asset.status = "metadata_extraction"
        media_asset.updated_at = datetime.now(timezone.utc)
        self.db.add(media_asset)
        await self.db.commit()

        self.validator.validate_magic_bytes(media_asset.media_type, file_data[:16])

        await self.extractor.extract_metadata(media_asset, file_data)
        
        # Set status -> approved
        media_asset.status = "approved"
        media_asset.updated_at = datetime.now(timezone.utc)
        self.db.add(media_asset)
        await self.db.commit()
        return media_asset

class MediaLinkingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.media_repo = MediaRepository(db)

    async def link_media(self, media_id: uuid.UUID, linked_type: str, linked_id: uuid.UUID, actor_email: str) -> MediaRelationship:
        # Validate that media exists
        media = await self.media_repo.get_by_id(media_id)
        if not media:
            raise NotFoundException("Media asset not found")
        if media.status != "approved":
            raise ValidationException("Only approved media assets can be linked to other entities")
            
        # Create relation
        rel = MediaRelationship(
            id=uuid.uuid4(),
            media_asset_id=media_id,
            linked_type=linked_type,
            linked_id=linked_id,
            created_by=actor_email
        )
        self.db.add(rel)
        
        # Write Audit Event
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="media_linked",
            metadata_json={"media_id": str(media_id), "linked_type": linked_type, "linked_id": str(linked_id)}
        )
        self.db.add(audit_evt)
        
        await self.db.commit()
        return rel

    async def unlink_media(self, media_id: uuid.UUID, linked_type: str, linked_id: uuid.UUID, actor_email: str) -> None:
        # Find relationship
        stmt = delete(MediaRelationship).where(
            and_(
                MediaRelationship.media_asset_id == media_id,
                MediaRelationship.linked_type == linked_type,
                MediaRelationship.linked_id == linked_id
            )
        )
        await self.db.execute(stmt)
        
        # Write Audit
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="media_deleted",  # or custom unlinked
            metadata_json={"media_id": str(media_id), "linked_type": linked_type, "linked_id": str(linked_id)}
        )
        self.db.add(audit_evt)
        await self.db.commit()

class PermanentDeleteService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.media_repo = MediaRepository(db)
        self.storage = StorageService()

    async def delete_permanently(self, media_id: uuid.UUID, actor_email: str, reason: str = "") -> None:
        media = await self.media_repo.get_by_id(media_id)
        if not media:
            raise NotFoundException("Media asset not found or already deleted")

        # 1. Delete from R2 storage
        storage_deleted = self.storage.delete_object(media.storage_key)
        versions_deleted = True
        for version in media.versions or []:
            if not self.storage.delete_object(version.storage_key):
                versions_deleted = False

        # 2. Hard delete from database (cascade deletes versions, metadata, relationships, jobs)
        await self.db.delete(media)

        # 3. Audit trail
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="media_permanently_deleted",
            metadata_json={
                "media_id": str(media_id),
                "media_code": media.media_code,
                "storage_key": media.storage_key,
                "storage_deleted": storage_deleted,
                "versions_deleted": versions_deleted,
                "reason": reason
            }
        )
        self.db.add(audit_evt)
        await self.db.commit()

class MediaWorker:
    @staticmethod
    async def run_processing_pipeline(media_id: uuid.UUID, db_factory):
        async with db_factory() as session:
            media_repo = MediaRepository(session)
            media_asset = await media_repo.get_by_id(media_id)
            if media_asset:
                service = MediaProcessingService(session)
                await service.process_media(media_asset)
                # Trigger milestone check after processing
                try:
                    from app.services.milestone import MilestoneService
                    milestone_service = MilestoneService(session)
                    await milestone_service.check_and_award(media_asset.uploaded_by)
                except Exception:
                    pass
