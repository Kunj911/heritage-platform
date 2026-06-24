from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, and_, DateTime
from typing import Optional, Sequence
import uuid
from datetime import datetime

from app.models.contributions import (
    Contribution,
    ContributionVersion,
    Review,
    Verification,
    ModerationAction
)

class ContributionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, contrib_id: uuid.UUID) -> Optional[Contribution]:
        # Pre-fetch reviews and verifications
        query = await self.db.execute(
            select(Contribution).where(
                and_(Contribution.id == contrib_id, Contribution.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def create(self, contrib: Contribution) -> Contribution:
        self.db.add(contrib)
        await self.db.flush()
        return contrib

    async def create_version(self, version: ContributionVersion) -> ContributionVersion:
        self.db.add(version)
        await self.db.flush()
        return version

    async def get_latest_version_number(self, contrib_id: uuid.UUID) -> int:
        query = await self.db.execute(
            select(ContributionVersion.version_number)
            .where(ContributionVersion.contribution_id == contrib_id)
            .order_by(ContributionVersion.version_number.desc())
            .limit(1)
        )
        val = query.scalars().first()
        return val if val is not None else 0

    async def list_contributions(
        self,
        status: Optional[str] = None,
        contributor_id: Optional[uuid.UUID] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Sequence[Contribution]:
        stmt = select(Contribution).where(Contribution.deleted_at.is_(None))
        
        if status:
            stmt = stmt.where(Contribution.status == status)
        if contributor_id:
            stmt = stmt.where(Contribution.contributor_id == contributor_id)
        if start_date:
            stmt = stmt.where(Contribution.created_at >= start_date)
        if end_date:
            stmt = stmt.where(Contribution.created_at <= end_date)
            
        stmt = stmt.order_by(Contribution.created_at.desc()).limit(limit).offset(offset)
        query = await self.db.execute(stmt)
        return query.scalars().all()

class ReviewRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, review_id: uuid.UUID) -> Optional[Review]:
        query = await self.db.execute(select(Review).where(Review.id == review_id))
        return query.scalars().first()

    async def create(self, review: Review) -> Review:
        self.db.add(review)
        await self.db.flush()
        return review

    async def list_by_contribution(self, contrib_id: uuid.UUID) -> Sequence[Review]:
        query = await self.db.execute(select(Review).where(Review.contribution_id == contrib_id))
        return query.scalars().all()

class VerificationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, ver_id: uuid.UUID) -> Optional[Verification]:
        query = await self.db.execute(select(Verification).where(Verification.id == ver_id))
        return query.scalars().first()

    async def create(self, ver: Verification) -> Verification:
        self.db.add(ver)
        await self.db.flush()
        return ver

    async def list_by_contribution(self, contrib_id: uuid.UUID) -> Sequence[Verification]:
        query = await self.db.execute(select(Verification).where(Verification.contribution_id == contrib_id))
        return query.scalars().all()

class ModerationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_action(self, action: ModerationAction) -> ModerationAction:
        self.db.add(action)
        await self.db.flush()
        return action

    async def list_actions(self, contrib_id: uuid.UUID) -> Sequence[ModerationAction]:
        query = await self.db.execute(
            select(ModerationAction)
            .where(ModerationAction.contribution_id == contrib_id)
            .order_by(ModerationAction.timestamp.desc())
        )
        return query.scalars().all()
