import uuid
from datetime import datetime, timezone
from typing import Optional, Any, Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family import (
    Family,
    FamilyMember,
    FamilyTradition,
    FamilyStory,
    FamilyMigration,
    FamilyRecipe,
    FamilyOccupation
)
from app.repositories.family import (
    FamilyRepository,
    FamilyMemberRepository,
    FamilyTraditionRepository,
    FamilyStoryRepository,
    FamilyMigrationRepository,
    FamilyRecipeRepository,
    FamilyOccupationRepository
)
from app.core.exceptions import (
    ValidationException,
    NotFoundException
)


class CreateFamilyService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyRepository(db)

    async def create_family(self, payload: Any, user_id: uuid.UUID) -> Family:
        family = Family(
            id=uuid.uuid4(),
            name=payload.name,
            origin_culture=payload.origin_culture,
            primary_language=payload.primary_language,
            cuisine_type=payload.cuisine_type,
            family_crest_url=payload.family_crest_url,
            description=payload.description,
            created_by=user_id,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        created = await self.repo.create(family)
        await self.db.commit()
        await self.db.refresh(created)
        return created


class GetFamilyService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyRepository(db)

    async def get_family(self, family_id: uuid.UUID) -> Family:
        family = await self.repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")
        return family

    async def list_user_families(self, user_id: uuid.UUID) -> Sequence[Family]:
        return await self.repo.list_by_user(user_id)


class UpdateFamilyService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyRepository(db)

    async def update_family(self, family_id: uuid.UUID, payload: Any) -> Family:
        family = await self.repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")

        if payload.name is not None:
            family.name = payload.name
        if payload.origin_culture is not None:
            family.origin_culture = payload.origin_culture
        if payload.primary_language is not None:
            family.primary_language = payload.primary_language
        if payload.cuisine_type is not None:
            family.cuisine_type = payload.cuisine_type
        if payload.family_crest_url is not None:
            family.family_crest_url = payload.family_crest_url
        if payload.description is not None:
            family.description = payload.description

        family.updated_at = datetime.now(timezone.utc)
        await self.repo.update(family)
        await self.db.commit()
        await self.db.refresh(family)
        return family


class DeleteFamilyService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyRepository(db)

    async def delete_family(self, family_id: uuid.UUID) -> None:
        family = await self.repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")
        family.deleted_at = datetime.now(timezone.utc)
        await self.repo.delete(family)
        await self.db.commit()


class AddFamilyMemberService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.family_repo = FamilyRepository(db)
        self.repo = FamilyMemberRepository(db)

    async def add_member(self, family_id: uuid.UUID, payload: Any) -> FamilyMember:
        family = await self.family_repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")

        member = FamilyMember(
            id=uuid.uuid4(),
            family_id=family_id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            relationship_type=payload.relationship_type,
            birth_year=payload.birth_year,
            death_year=payload.death_year,
            biography=payload.biography,
            photo_url=payload.photo_url,
            generation=payload.generation,
            parent_id=payload.parent_id,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        created = await self.repo.create(member)
        await self.db.commit()
        await self.db.refresh(created)
        return created


class GetFamilyMembersService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyMemberRepository(db)

    async def get_members(self, family_id: uuid.UUID) -> Sequence[FamilyMember]:
        return await self.repo.list_by_family(family_id)


class AddFamilyTraditionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.family_repo = FamilyRepository(db)
        self.repo = FamilyTraditionRepository(db)

    async def add_tradition(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyTradition:
        family = await self.family_repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")

        tradition = FamilyTradition(
            id=uuid.uuid4(),
            family_id=family_id,
            name=payload.name,
            category=payload.category,
            description=payload.description,
            frequency=payload.frequency,
            origin_story=payload.origin_story,
            media_urls=payload.media_urls,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        created = await self.repo.create(tradition)
        await self.db.commit()
        await self.db.refresh(created)
        return created


class GetFamilyTraditionsService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyTraditionRepository(db)

    async def get_traditions(self, family_id: uuid.UUID, category: Optional[str] = None) -> Sequence[FamilyTradition]:
        return await self.repo.list_by_family(family_id, category)


class AddFamilyStoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.family_repo = FamilyRepository(db)
        self.repo = FamilyStoryRepository(db)

    async def add_story(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyStory:
        family = await self.family_repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")

        story = FamilyStory(
            id=uuid.uuid4(),
            family_id=family_id,
            title=payload.title,
            narrative=payload.narrative,
            storyteller_id=payload.storyteller_id,
            era=payload.era,
            location_id=payload.location_id,
            media_urls=payload.media_urls,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        created = await self.repo.create(story)
        await self.db.commit()
        await self.db.refresh(created)
        return created


class GetFamilyStoriesService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyStoryRepository(db)

    async def get_stories(self, family_id: uuid.UUID) -> Sequence[FamilyStory]:
        return await self.repo.list_by_family(family_id)


class AddFamilyMigrationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.family_repo = FamilyRepository(db)
        self.repo = FamilyMigrationRepository(db)

    async def add_migration(self, family_id: uuid.UUID, payload: Any, actor: str = "") -> FamilyMigration:
        family = await self.family_repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")

        migration = FamilyMigration(
            id=uuid.uuid4(),
            family_id=family_id,
            migration_title=payload.migration_title,
            person_id=payload.person_id,
            from_location=payload.from_location,
            to_location=payload.to_location,
            year=payload.year,
            migration_date=payload.migration_date,
            reason=payload.reason,
            story=payload.story,
            photos=payload.photos,
            documents=payload.documents,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        created = await self.repo.create(migration)
        await self.db.commit()
        await self.db.refresh(created)
        return created


class GetFamilyMigrationsService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyMigrationRepository(db)

    async def get_migrations(self, family_id: uuid.UUID) -> Sequence[FamilyMigration]:
        return await self.repo.list_by_family(family_id)

    async def get_migration(self, migration_id: uuid.UUID) -> FamilyMigration:
        migration = await self.repo.get_by_id(migration_id)
        if not migration:
            raise NotFoundException("Migration record not found")
        return migration

    async def list_all_migrations(self) -> Sequence[FamilyMigration]:
        return await self.repo.list_by_family(family_id=None)  # placeholder, extend as needed


class UpdateFamilyMigrationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyMigrationRepository(db)

    async def update_migration(self, migration_id: uuid.UUID, payload: Any) -> FamilyMigration:
        migration = await self.repo.get_by_id(migration_id)
        if not migration:
            raise NotFoundException("Migration record not found")

        if payload.migration_title is not None:
            migration.migration_title = payload.migration_title
        if payload.person_id is not None:
            migration.person_id = payload.person_id
        if payload.from_location is not None:
            migration.from_location = payload.from_location
        if payload.to_location is not None:
            migration.to_location = payload.to_location
        if payload.year is not None:
            migration.year = payload.year
        if payload.migration_date is not None:
            migration.migration_date = payload.migration_date
        if payload.reason is not None:
            migration.reason = payload.reason
        if payload.story is not None:
            migration.story = payload.story
        if payload.photos is not None:
            migration.photos = payload.photos
        if payload.documents is not None:
            migration.documents = payload.documents

        migration.updated_at = datetime.now(timezone.utc)
        await self.repo.update(migration)
        await self.db.commit()
        await self.db.refresh(migration)
        return migration


class DeleteFamilyMigrationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyMigrationRepository(db)

    async def delete_migration(self, migration_id: uuid.UUID) -> None:
        migration = await self.repo.get_by_id(migration_id)
        if not migration:
            raise NotFoundException("Migration record not found")
        await self.repo.delete(migration)
        await self.db.commit()


class AddFamilyRecipeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.family_repo = FamilyRepository(db)
        self.repo = FamilyRecipeRepository(db)

    async def add_recipe(self, family_id: uuid.UUID, payload: Any) -> FamilyRecipe:
        family = await self.family_repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")

        recipe = FamilyRecipe(
            id=uuid.uuid4(),
            family_id=family_id,
            title=payload.title,
            description=payload.description,
            ingredients=payload.ingredients,
            instructions=payload.instructions,
            cooking_time=payload.cooking_time,
            serving_size=payload.serving_size,
            origin_region=payload.origin_region,
            created_by_member_id=payload.created_by_member_id,
            visibility=payload.visibility or "family_only",
            cover_image=payload.cover_image,
            recipe_video=payload.recipe_video,
            generation_source=payload.generation_source,
            family_branch_id=payload.family_branch_id,
            is_featured=payload.is_featured or False,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        created = await self.repo.create(recipe)
        await self.db.commit()
        await self.db.refresh(created)
        return created


class GetFamilyRecipesService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyRecipeRepository(db)

    async def get_recipes(self, family_id: uuid.UUID) -> Sequence[FamilyRecipe]:
        return await self.repo.list_by_family(family_id)

    async def get_recipe(self, recipe_id: uuid.UUID) -> FamilyRecipe:
        recipe = await self.repo.get_by_id(recipe_id)
        if not recipe:
            raise NotFoundException("Recipe not found")
        return recipe


class UpdateFamilyRecipeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyRecipeRepository(db)

    async def update_recipe(self, recipe_id: uuid.UUID, payload: Any) -> FamilyRecipe:
        recipe = await self.repo.get_by_id(recipe_id)
        if not recipe:
            raise NotFoundException("Recipe not found")

        if payload.title is not None:
            recipe.title = payload.title
        if payload.description is not None:
            recipe.description = payload.description
        if payload.ingredients is not None:
            recipe.ingredients = payload.ingredients
        if payload.instructions is not None:
            recipe.instructions = payload.instructions
        if payload.cooking_time is not None:
            recipe.cooking_time = payload.cooking_time
        if payload.serving_size is not None:
            recipe.serving_size = payload.serving_size
        if payload.origin_region is not None:
            recipe.origin_region = payload.origin_region
        if payload.created_by_member_id is not None:
            recipe.created_by_member_id = payload.created_by_member_id
        if payload.visibility is not None:
            recipe.visibility = payload.visibility
        if payload.cover_image is not None:
            recipe.cover_image = payload.cover_image
        if payload.recipe_video is not None:
            recipe.recipe_video = payload.recipe_video
        if payload.generation_source is not None:
            recipe.generation_source = payload.generation_source
        if payload.family_branch_id is not None:
            recipe.family_branch_id = payload.family_branch_id
        if payload.is_featured is not None:
            recipe.is_featured = payload.is_featured

        recipe.updated_at = datetime.now(timezone.utc)
        await self.repo.update(recipe)
        await self.db.commit()
        await self.db.refresh(recipe)
        return recipe


class DeleteFamilyRecipeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyRecipeRepository(db)

    async def delete_recipe(self, recipe_id: uuid.UUID) -> None:
        recipe = await self.repo.get_by_id(recipe_id)
        if not recipe:
            raise NotFoundException("Recipe not found")
        await self.repo.delete(recipe)
        await self.db.commit()


class AddFamilyOccupationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.family_repo = FamilyRepository(db)
        self.repo = FamilyOccupationRepository(db)

    async def add_occupation(self, family_id: uuid.UUID, payload: Any) -> FamilyOccupation:
        family = await self.family_repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")

        occupation = FamilyOccupation(
            id=uuid.uuid4(),
            family_id=family_id,
            occupation_name=payload.occupation_name,
            description=payload.description,
            generation_practiced=payload.generation_practiced,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        created = await self.repo.create(occupation)
        await self.db.commit()
        await self.db.refresh(created)
        return created


class GetFamilyOccupationsService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = FamilyOccupationRepository(db)

    async def get_occupations(self, family_id: uuid.UUID) -> Sequence[FamilyOccupation]:
        return await self.repo.list_by_family(family_id)
