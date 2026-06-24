from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, and_
from typing import Optional, Sequence
import uuid

from app.models.registry import HistoricalPeriod, HeritageCategory, Location, HeritageAsset, HeritageTag

class HistoricalPeriodRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, period_id: uuid.UUID) -> Optional[HistoricalPeriod]:
        query = await self.db.execute(select(HistoricalPeriod).where(HistoricalPeriod.id == period_id))
        return query.scalars().first()

    async def list_all(self) -> Sequence[HistoricalPeriod]:
        query = await self.db.execute(select(HistoricalPeriod).order_by(HistoricalPeriod.ordering))
        return query.scalars().all()

    async def create(self, period: HistoricalPeriod) -> HistoricalPeriod:
        self.db.add(period)
        await self.db.flush()
        return period

class CategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, cat_id: uuid.UUID) -> Optional[HeritageCategory]:
        query = await self.db.execute(select(HeritageCategory).where(HeritageCategory.id == cat_id))
        return query.scalars().first()

    async def get_by_slug(self, slug: str) -> Optional[HeritageCategory]:
        query = await self.db.execute(select(HeritageCategory).where(HeritageCategory.slug == slug))
        return query.scalars().first()

    async def list_all(self) -> Sequence[HeritageCategory]:
        query = await self.db.execute(select(HeritageCategory))
        return query.scalars().all()

    async def create(self, category: HeritageCategory) -> HeritageCategory:
        self.db.add(category)
        await self.db.flush()
        return category

class LocationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, loc_id: uuid.UUID) -> Optional[Location]:
        query = await self.db.execute(select(Location).where(Location.id == loc_id))
        return query.scalars().first()

    async def create(self, location: Location) -> Location:
        self.db.add(location)
        await self.db.flush()
        return location

class HeritageRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, asset_id: uuid.UUID) -> Optional[HeritageAsset]:
        query = await self.db.execute(
            select(HeritageAsset).where(
                and_(HeritageAsset.id == asset_id, HeritageAsset.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def get_by_slug(self, slug: str) -> Optional[HeritageAsset]:
        query = await self.db.execute(
            select(HeritageAsset).where(
                and_(HeritageAsset.slug == slug, HeritageAsset.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def get_by_code(self, code: str) -> Optional[HeritageAsset]:
        query = await self.db.execute(
            select(HeritageAsset).where(
                and_(HeritageAsset.asset_code == code, HeritageAsset.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def create(self, asset: HeritageAsset) -> HeritageAsset:
        self.db.add(asset)
        await self.db.flush()
        return asset

    async def list_assets(
        self,
        search: Optional[str] = None,
        category_id: Optional[uuid.UUID] = None,
        heritage_type: Optional[str] = None,
        verification_status: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Sequence[HeritageAsset]:
        stmt = select(HeritageAsset).where(HeritageAsset.deleted_at.is_(None))
        
        if search:
            stmt = stmt.where(
                or_(
                    HeritageAsset.title.ilike(f"%{search}%"),
                    HeritageAsset.slug.ilike(f"%{search}%")
                )
            )
        if category_id:
            stmt = stmt.where(HeritageAsset.category_id == category_id)
        if heritage_type:
            stmt = stmt.where(HeritageAsset.heritage_type == heritage_type)
        if verification_status:
            stmt = stmt.where(HeritageAsset.verification_status == verification_status)
            
        stmt = stmt.limit(limit).offset(offset)
        query = await self.db.execute(stmt)
        return query.scalars().all()
