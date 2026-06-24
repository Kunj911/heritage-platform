from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.schemas.registry import (
    LocationCreate,
    LocationResponse,
    CategoryResponse,
    TagResponse,
    HistoricalPeriodResponse,
    HeritageAssetCreate,
    HeritageAssetUpdate,
    HeritageAssetResponse
)
from app.services.registry import (
    CreateLocationService,
    CreateHeritageAssetService,
    UpdateHeritageAssetService,
    GetHeritageAssetService,
    ListHeritageAssetsService,
    DeleteHeritageAssetService
)
from app.repositories.registry import (
    CategoryRepository,
    HistoricalPeriodRepository
)
from app.api.dependencies import require_permission, get_current_user
from app.models.auth import User
from app.models.registry import HeritageTag
from sqlalchemy.future import select

router = APIRouter(tags=["Heritage Registry"])

# Locations
@router.post("/locations", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
async def create_location(
    payload: LocationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create"))
) -> LocationResponse:
    service = CreateLocationService(db)
    loc = await service.create_location(
        latitude=payload.latitude,
        longitude=payload.longitude,
        address=payload.address,
        city=payload.city,
        state=payload.state,
        country=payload.country,
        region=payload.region
    )
    return LocationResponse.model_validate(loc)

@router.get("/locations/{id}", response_model=LocationResponse, status_code=status.HTTP_200_OK)
async def get_location(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> LocationResponse:
    from app.repositories.registry import LocationRepository
    repo = LocationRepository(db)
    loc = await repo.get_by_id(id)
    if not loc:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Location not found")
    return LocationResponse.model_validate(loc)


# Categories, Tags, Historical Periods
@router.get("/categories", response_model=list[CategoryResponse], status_code=status.HTTP_200_OK)
async def list_categories(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[CategoryResponse]:
    repo = CategoryRepository(db)
    cats = await repo.list_all()
    return [CategoryResponse.model_validate(c) for c in cats]

@router.get("/tags", response_model=list[TagResponse], status_code=status.HTTP_200_OK)
async def list_tags(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[TagResponse]:
    query = await db.execute(select(HeritageTag))
    tags = query.scalars().all()
    return [TagResponse.model_validate(t) for t in tags]

@router.get("/historical-periods", response_model=list[HistoricalPeriodResponse], status_code=status.HTTP_200_OK)
async def list_periods(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[HistoricalPeriodResponse]:
    repo = HistoricalPeriodRepository(db)
    periods = await repo.list_all()
    return [HistoricalPeriodResponse.model_validate(p) for p in periods]


# Heritage Assets
@router.post("/heritage-assets", response_model=HeritageAssetResponse, status_code=status.HTTP_201_CREATED)
async def create_asset(
    payload: HeritageAssetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create"))
) -> HeritageAssetResponse:
    service = CreateHeritageAssetService(db)
    asset = await service.create_asset(payload=payload, actor=current_user.email)
    return HeritageAssetResponse.model_validate(asset)

@router.get("/heritage-assets", response_model=list[HeritageAssetResponse], status_code=status.HTTP_200_OK)
async def list_assets(
    search: Optional[str] = None,
    category_id: Optional[UUID] = None,
    heritage_type: Optional[str] = None,
    verification_status: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[HeritageAssetResponse]:
    service = ListHeritageAssetsService(db)
    assets = await service.list_assets(
        search=search,
        category_id=category_id,
        heritage_type=heritage_type,
        verification_status=verification_status,
        limit=limit,
        offset=offset
    )
    return [HeritageAssetResponse.model_validate(a) for a in assets]

@router.get("/heritage-assets/{id}", response_model=HeritageAssetResponse, status_code=status.HTTP_200_OK)
async def get_asset(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> HeritageAssetResponse:
    service = GetHeritageAssetService(db)
    asset = await service.get_asset(asset_id=id)
    return HeritageAssetResponse.model_validate(asset)

@router.patch("/heritage-assets/{id}", response_model=HeritageAssetResponse, status_code=status.HTTP_200_OK)
async def update_asset(
    id: UUID,
    payload: HeritageAssetUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update"))
) -> HeritageAssetResponse:
    service = UpdateHeritageAssetService(db)
    asset = await service.update_asset(asset_id=id, payload=payload, actor=current_user.email)
    return HeritageAssetResponse.model_validate(asset)

@router.delete("/heritage-assets/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_asset(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete"))
) -> Response:
    service = DeleteHeritageAssetService(db)
    await service.delete_asset(asset_id=id, actor=current_user.email)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
