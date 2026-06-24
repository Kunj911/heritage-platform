from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, and_
from typing import Optional, Sequence
import uuid

from app.models.family import (
    Family,
    FamilyMember,
    FamilyTradition,
    FamilyStory,
    FamilyMigration,
    FamilyRecipe,
    FamilyOccupation
)


class FamilyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, family_id: uuid.UUID) -> Optional[Family]:
        query = await self.db.execute(
            select(Family).where(
                and_(Family.id == family_id, Family.deleted_at.is_(None))
            )
        )
        return query.scalars().first()

    async def list_by_user(self, user_id: uuid.UUID) -> Sequence[Family]:
        query = await self.db.execute(
            select(Family).where(
                and_(Family.created_by == user_id, Family.deleted_at.is_(None))
            )
        )
        return query.scalars().all()

    async def create(self, family: Family) -> Family:
        self.db.add(family)
        await self.db.flush()
        return family

    async def update(self, family: Family) -> Family:
        self.db.add(family)
        await self.db.flush()
        return family

    async def delete(self, family: Family) -> None:
        self.db.add(family)
        await self.db.flush()


class FamilyMemberRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, member_id: uuid.UUID) -> Optional[FamilyMember]:
        query = await self.db.execute(
            select(FamilyMember).where(FamilyMember.id == member_id)
        )
        return query.scalars().first()

    async def list_by_family(self, family_id: uuid.UUID) -> Sequence[FamilyMember]:
        query = await self.db.execute(
            select(FamilyMember)
            .where(FamilyMember.family_id == family_id)
            .order_by(FamilyMember.generation, FamilyMember.birth_year)
        )
        return query.scalars().all()

    async def create(self, member: FamilyMember) -> FamilyMember:
        self.db.add(member)
        await self.db.flush()
        return member


class FamilyTraditionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_by_family(self, family_id: uuid.UUID, category: Optional[str] = None) -> Sequence[FamilyTradition]:
        stmt = select(FamilyTradition).where(FamilyTradition.family_id == family_id)
        if category:
            stmt = stmt.where(FamilyTradition.category == category)
        stmt = stmt.order_by(FamilyTradition.created_at.desc())
        query = await self.db.execute(stmt)
        return query.scalars().all()

    async def create(self, tradition: FamilyTradition) -> FamilyTradition:
        self.db.add(tradition)
        await self.db.flush()
        return tradition


class FamilyStoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_by_family(self, family_id: uuid.UUID) -> Sequence[FamilyStory]:
        query = await self.db.execute(
            select(FamilyStory)
            .where(FamilyStory.family_id == family_id)
            .order_by(FamilyStory.created_at.desc())
        )
        return query.scalars().all()

    async def create(self, story: FamilyStory) -> FamilyStory:
        self.db.add(story)
        await self.db.flush()
        return story


class FamilyMigrationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, migration_id: uuid.UUID) -> Optional[FamilyMigration]:
        query = await self.db.execute(
            select(FamilyMigration).where(FamilyMigration.id == migration_id)
        )
        return query.scalars().first()

    async def list_by_family(self, family_id: uuid.UUID) -> Sequence[FamilyMigration]:
        query = await self.db.execute(
            select(FamilyMigration)
            .where(FamilyMigration.family_id == family_id)
            .order_by(FamilyMigration.year)
        )
        return query.scalars().all()

    async def create(self, migration: FamilyMigration) -> FamilyMigration:
        self.db.add(migration)
        await self.db.flush()
        return migration

    async def update(self, migration: FamilyMigration) -> FamilyMigration:
        self.db.add(migration)
        await self.db.flush()
        return migration

    async def delete(self, migration: FamilyMigration) -> None:
        await self.db.delete(migration)
        await self.db.flush()


class FamilyRecipeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, recipe_id: uuid.UUID) -> Optional[FamilyRecipe]:
        query = await self.db.execute(
            select(FamilyRecipe).where(FamilyRecipe.id == recipe_id)
        )
        return query.scalars().first()

    async def list_by_family(self, family_id: uuid.UUID) -> Sequence[FamilyRecipe]:
        query = await self.db.execute(
            select(FamilyRecipe)
            .where(FamilyRecipe.family_id == family_id)
            .order_by(FamilyRecipe.created_at.desc())
        )
        return query.scalars().all()

    async def list_all(self) -> Sequence[FamilyRecipe]:
        query = await self.db.execute(
            select(FamilyRecipe).order_by(FamilyRecipe.created_at.desc())
        )
        return query.scalars().all()

    async def create(self, recipe: FamilyRecipe) -> FamilyRecipe:
        self.db.add(recipe)
        await self.db.flush()
        return recipe

    async def update(self, recipe: FamilyRecipe) -> FamilyRecipe:
        self.db.add(recipe)
        await self.db.flush()
        return recipe

    async def delete(self, recipe: FamilyRecipe) -> None:
        await self.db.delete(recipe)
        await self.db.flush()


class FamilyOccupationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_by_family(self, family_id: uuid.UUID) -> Sequence[FamilyOccupation]:
        query = await self.db.execute(
            select(FamilyOccupation)
            .where(FamilyOccupation.family_id == family_id)
            .order_by(FamilyOccupation.created_at.desc())
        )
        return query.scalars().all()

    async def create(self, occupation: FamilyOccupation) -> FamilyOccupation:
        self.db.add(occupation)
        await self.db.flush()
        return occupation
