import uuid
from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, desc

from app.models.media import MediaAsset, MediaMetadata, MediaProcessingJob

class MediaRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, media_id: uuid.UUID) -> Optional[MediaAsset]:
        query = await self.db.execute(
            select(MediaAsset).where(
                and_(MediaAsset.id == media_id, MediaAsset.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def get_by_code(self, media_code: str) -> Optional[MediaAsset]:
        query = await self.db.execute(
            select(MediaAsset).where(
                and_(MediaAsset.media_code == media_code, MediaAsset.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def get_by_storage_key(self, storage_key: str) -> Optional[MediaAsset]:
        query = await self.db.execute(
            select(MediaAsset).where(
                and_(MediaAsset.storage_key == storage_key, MediaAsset.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def create(self, media_asset: MediaAsset) -> MediaAsset:
        self.db.add(media_asset)
        await self.db.flush()
        return media_asset

    async def list_assets(
        self,
        status: Optional[str] = None,
        uploaded_by: Optional[uuid.UUID] = None,
        media_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Sequence[MediaAsset]:
        stmt = select(MediaAsset).where(MediaAsset.deleted_at.is_(None))
        
        if status:
            stmt = stmt.where(MediaAsset.status == status)
        if uploaded_by:
            stmt = stmt.where(MediaAsset.uploaded_by == uploaded_by)
        if media_type:
            stmt = stmt.where(MediaAsset.media_type == media_type)
            
        stmt = stmt.limit(limit).offset(offset)
        query = await self.db.execute(stmt)
        return query.scalars().all()

class MediaMetadataRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_media_id(self, media_id: uuid.UUID) -> Optional[MediaMetadata]:
        query = await self.db.execute(
            select(MediaMetadata).where(MediaMetadata.media_asset_id == media_id)
        )
        return query.scalars().first()

    async def create(self, metadata: MediaMetadata) -> MediaMetadata:
        self.db.add(metadata)
        await self.db.flush()
        return metadata

class MediaJobRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, job_id: uuid.UUID) -> Optional[MediaProcessingJob]:
        query = await self.db.execute(
            select(MediaProcessingJob).where(MediaProcessingJob.id == job_id)
        )
        return query.scalars().first()

    async def get_latest_job(self, media_id: uuid.UUID, job_type: str) -> Optional[MediaProcessingJob]:
        query = await self.db.execute(
            select(MediaProcessingJob)
            .where(
                and_(
                    MediaProcessingJob.media_asset_id == media_id,
                    MediaProcessingJob.job_type == job_type
                )
            )
            .order_by(desc(MediaProcessingJob.created_at))
        )
        return query.scalars().first()

    async def create(self, job: MediaProcessingJob) -> MediaProcessingJob:
        self.db.add(job)
        await self.db.flush()
        return job
