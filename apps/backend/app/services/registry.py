import uuid
from datetime import datetime, timezone
from typing import Optional, Any, Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2.elements import WKTElement

from app.models.registry import HeritageAsset, Location, IntangibleHeritage
from app.repositories.registry import (
    HeritageRepository,
    LocationRepository,
    CategoryRepository,
    HistoricalPeriodRepository
)
from app.core.exceptions import (
    ValidationException,
    NotFoundException
)
from app.core.config import settings

class CreateLocationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.loc_repo = LocationRepository(db)

    async def create_location(self, latitude: Optional[float], longitude: Optional[float], address: Optional[str], city: Optional[str], state: Optional[str], country: str, region: Optional[str] = None) -> Location:
        geom_val = None
        if latitude is not None and longitude is not None:
            if "sqlite" in settings.DATABASE_URL:
                geom_val = f"POINT({longitude} {latitude})"
            else:
                geom_val = WKTElement(f"POINT({longitude} {latitude})", srid=4326)

        loc = Location(
            id=uuid.uuid4(),
            latitude=latitude,
            longitude=longitude,
            geom=geom_val,
            address=address,
            city=city,
            state=state,
            country=country,
            region=region
        )
        created_loc = await self.loc_repo.create(loc)
        await self.db.commit()
        return created_loc

class CreateHeritageAssetService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.asset_repo = HeritageRepository(db)
        self.cat_repo = CategoryRepository(db)
        self.period_repo = HistoricalPeriodRepository(db)
        self.loc_repo = LocationRepository(db)

    async def create_asset(self, payload: Any, actor: str) -> HeritageAsset:
        # 1. Validate unique slug
        chk_slug = await self.asset_repo.get_by_slug(payload.slug)
        if chk_slug:
            raise ValidationException(f"Heritage asset slug '{payload.slug}' already exists")

        # 2. Validate unique asset_code
        chk_code = await self.asset_repo.get_by_code(payload.asset_code)
        if chk_code:
            raise ValidationException(f"Heritage asset code '{payload.asset_code}' already exists")

        # 3. Validate FK references
        if payload.category_id:
            cat = await self.cat_repo.get_by_id(payload.category_id)
            if not cat:
                raise ValidationException(f"Category ID '{payload.category_id}' does not exist")
                
        if payload.historical_period_id:
            period = await self.period_repo.get_by_id(payload.historical_period_id)
            if not period:
                raise ValidationException(f"Historical Period ID '{payload.historical_period_id}' does not exist")
                
        if payload.location_id:
            loc = await self.loc_repo.get_by_id(payload.location_id)
            if not loc:
                raise ValidationException(f"Location ID '{payload.location_id}' does not exist")

        # 4. Initialize asset
        asset = HeritageAsset(
            id=uuid.uuid4(),
            asset_code=payload.asset_code,
            title=payload.title,
            slug=payload.slug,
            summary=payload.summary,
            description=payload.description,
            heritage_type=payload.heritage_type,
            preservation_status=payload.preservation_status,
            visibility_level=payload.visibility_level,
            verification_status="pending",
            category_id=payload.category_id,
            historical_period_id=payload.historical_period_id,
            location_id=payload.location_id,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )

        # 5. Handle Intangible details if intangible type
        if payload.heritage_type == "intangible":
            details = payload.intangible_details
            if not details:
                raise ValidationException("Intangible details are required for heritage type 'intangible'")
            
            asset.intangible_details = IntangibleHeritage(
                heritage_asset_id=asset.id,
                practice_frequency=details.practice_frequency,
                associated_community=details.associated_community,
                threat_level=details.threat_level,
                documentation_status=details.documentation_status
            )

        created_asset = await self.asset_repo.create(asset)
        await self.db.commit()
        await self.db.refresh(created_asset)
        return created_asset

class UpdateHeritageAssetService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.asset_repo = HeritageRepository(db)
        self.cat_repo = CategoryRepository(db)
        self.period_repo = HistoricalPeriodRepository(db)
        self.loc_repo = LocationRepository(db)

    async def update_asset(self, asset_id: uuid.UUID, payload: Any, actor: str) -> HeritageAsset:
        asset = await self.asset_repo.get_by_id(asset_id)
        if not asset:
            raise NotFoundException("Heritage asset not found or deleted")

        # Validate unique slug if updated
        if payload.slug and payload.slug != asset.slug:
            chk_slug = await self.asset_repo.get_by_slug(payload.slug)
            if chk_slug:
                raise ValidationException(f"Heritage asset slug '{payload.slug}' already exists")

        # Validate FK references if updated
        if payload.category_id and payload.category_id != asset.category_id:
            cat = await self.cat_repo.get_by_id(payload.category_id)
            if not cat:
                raise ValidationException(f"Category ID '{payload.category_id}' does not exist")
                
        if payload.historical_period_id and payload.historical_period_id != asset.historical_period_id:
            period = await self.period_repo.get_by_id(payload.historical_period_id)
            if not period:
                raise ValidationException(f"Historical Period ID '{payload.historical_period_id}' does not exist")
                
        if payload.location_id and payload.location_id != asset.location_id:
            loc = await self.loc_repo.get_by_id(payload.location_id)
            if not loc:
                raise ValidationException(f"Location ID '{payload.location_id}' does not exist")

        # Update core fields
        if payload.title is not None:
            asset.title = payload.title
        if payload.slug is not None:
            asset.slug = payload.slug
        if payload.summary is not None:
            asset.summary = payload.summary
        if payload.description is not None:
            asset.description = payload.description
        if payload.preservation_status is not None:
            asset.preservation_status = payload.preservation_status
        if payload.visibility_level is not None:
            asset.visibility_level = payload.visibility_level
            
        if payload.category_id is not None:
            asset.category_id = payload.category_id
        if payload.historical_period_id is not None:
            asset.historical_period_id = payload.historical_period_id
        if payload.location_id is not None:
            asset.location_id = payload.location_id

        # Update Intangible details
        if asset.heritage_type == "intangible" and payload.intangible_details is not None:
            details = payload.intangible_details
            if not asset.intangible_details:
                asset.intangible_details = IntangibleHeritage(
                    heritage_asset_id=asset.id,
                    practice_frequency=details.practice_frequency,
                    associated_community=details.associated_community,
                    threat_level=details.threat_level,
                    documentation_status=details.documentation_status
                )
            else:
                if details.practice_frequency is not None:
                    asset.intangible_details.practice_frequency = details.practice_frequency
                if details.associated_community is not None:
                    asset.intangible_details.associated_community = details.associated_community
                if details.threat_level is not None:
                    asset.intangible_details.threat_level = details.threat_level
                if details.documentation_status is not None:
                    asset.intangible_details.documentation_status = details.documentation_status

        asset.updated_by = actor
        asset.updated_at = datetime.now(timezone.utc)
        self.db.add(asset)
        await self.db.commit()
        await self.db.refresh(asset)
        return asset

class GetHeritageAssetService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.asset_repo = HeritageRepository(db)

    async def get_asset(self, asset_id: uuid.UUID) -> HeritageAsset:
        asset = await self.asset_repo.get_by_id(asset_id)
        if not asset:
            raise NotFoundException("Heritage asset not found or deleted")
        return asset

class ListHeritageAssetsService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.asset_repo = HeritageRepository(db)

    async def list_assets(
        self,
        search: Optional[str] = None,
        category_id: Optional[uuid.UUID] = None,
        heritage_type: Optional[str] = None,
        verification_status: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Sequence[HeritageAsset]:
        return await self.asset_repo.list_assets(
            search=search,
            category_id=category_id,
            heritage_type=heritage_type,
            verification_status=verification_status,
            limit=limit,
            offset=offset
        )

class DeleteHeritageAssetService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.asset_repo = HeritageRepository(db)

    async def delete_asset(self, asset_id: uuid.UUID, actor: str) -> None:
        asset = await self.asset_repo.get_by_id(asset_id)
        if not asset:
            raise NotFoundException("Heritage asset not found or deleted")

        asset.deleted_at = datetime.now(timezone.utc)
        asset.updated_by = actor
        self.db.add(asset)
        await self.db.commit()
