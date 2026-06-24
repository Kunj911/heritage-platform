import uuid
from datetime import datetime, timezone
from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, desc

from app.models.search import (
    SearchIndex,
    SearchSyncJob,
    SearchQuery,
    SearchClick,
    SearchSuggestion
)

class SearchRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_index_by_name(self, index_name: str) -> Optional[SearchIndex]:
        query = await self.db.execute(
            select(SearchIndex).where(
                and_(SearchIndex.index_name == index_name, SearchIndex.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def list_active_indexes(self) -> Sequence[SearchIndex]:
        query = await self.db.execute(
            select(SearchIndex).where(
                and_(SearchIndex.status == "active", SearchIndex.deleted_at.is_(None))
            )
        )
        return query.scalars().all()

    async def create_index_record(self, index: SearchIndex) -> SearchIndex:
        self.db.add(index)
        await self.db.flush()
        return index

    async def get_suggestions(self, prefix: str, limit: int = 10) -> Sequence[SearchSuggestion]:
        query = await self.db.execute(
            select(SearchSuggestion)
            .where(SearchSuggestion.phrase.ilike(f"{prefix}%"))
            .order_by(desc(SearchSuggestion.popularity))
            .limit(limit)
        )
        return query.scalars().all()

    async def upsert_suggestion(self, phrase: str, increment: int = 1) -> SearchSuggestion:
        query = await self.db.execute(
            select(SearchSuggestion).where(SearchSuggestion.phrase == phrase)
        )
        suggestion = query.scalars().first()
        
        if suggestion:
            suggestion.popularity += increment
            suggestion.updated_at = datetime.now(timezone.utc)
        else:
            suggestion = SearchSuggestion(
                id=uuid.uuid4(),
                phrase=phrase,
                popularity=increment,
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc)
            )
            self.db.add(suggestion)
            
        await self.db.flush()
        return suggestion

class SearchAnalyticsRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_query_record(self, query: SearchQuery) -> SearchQuery:
        self.db.add(query)
        await self.db.flush()
        return query

    async def create_click_record(self, click: SearchClick) -> SearchClick:
        self.db.add(click)
        await self.db.flush()
        return click

    async def get_popular_queries(self, limit: int = 10) -> Sequence[SearchQuery]:
        # Simple query aggregator
        query = await self.db.execute(
            select(SearchQuery)
            .order_by(desc(SearchQuery.created_at))
            .limit(limit)
        )
        return query.scalars().all()

class SearchSyncRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_sync_job(self, job: SearchSyncJob) -> SearchSyncJob:
        self.db.add(job)
        await self.db.flush()
        return job

    async def get_sync_job_by_id(self, job_id: uuid.UUID) -> Optional[SearchSyncJob]:
        query = await self.db.execute(
            select(SearchSyncJob).where(SearchSyncJob.id == job_id)
        )
        return query.scalars().first()

    async def get_latest_sync_job(self, job_type: str) -> Optional[SearchSyncJob]:
        query = await self.db.execute(
            select(SearchSyncJob)
            .where(SearchSyncJob.job_type == job_type)
            .order_by(desc(SearchSyncJob.created_at))
        )
        return query.scalars().first()
