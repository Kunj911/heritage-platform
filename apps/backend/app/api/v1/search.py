import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, status, Query, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import decode_token
from app.api.dependencies import security_scheme, require_permission
from app.models.auth import User
from app.schemas.search import (
    SearchRequestSchema,
    SearchResponseSchema,
    GeoSearchRequestSchema,
    AutocompleteResponseSchema,
    RelatedAssetResponseSchema,
    SearchClickRequestSchema
)
from app.services.search import (
    SearchAssetsService,
    AutocompleteService,
    RelatedContentService,
    SearchAnalyticsService,
    IndexSynchronizationService
)

router = APIRouter(tags=["Search & Discovery"])

async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    if not credentials:
        return None
    try:
        token = credentials.credentials
        payload = decode_token(token)
        if payload.get("type") != "access":
            return None
        user_id = payload.get("user_id")
        if not user_id:
            return None
        query = await db.execute(
            select(User)
            .where(User.id == user_id)
            .options(selectinload(User.roles))
        )
        user = query.scalars().first()
        if not user or user.deleted_at is not None or user.status != "active":
            return None
        return user
    except Exception:
        return None

@router.post("/search", response_model=SearchResponseSchema, status_code=status.HTTP_200_OK)
async def full_text_search(
    payload: SearchRequestSchema,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> SearchResponseSchema:
    service = SearchAssetsService(db)
    res = await service.search(
        query_text=payload.query_text,
        categories=payload.categories,
        tags=payload.tags,
        heritage_type=payload.heritage_type,
        preservation_status=payload.preservation_status,
        historical_period=payload.historical_period,
        page=payload.page,
        size=payload.size,
        current_user=current_user
    )
    return SearchResponseSchema.model_validate(res)

@router.get("/search/autocomplete", response_model=AutocompleteResponseSchema, status_code=status.HTTP_200_OK)
async def autocomplete(
    q: str = Query(..., min_length=2, description="Prefix prefix text for autocomplete"),
    db: AsyncSession = Depends(get_db)
) -> AutocompleteResponseSchema:
    service = AutocompleteService(db)
    suggestions = await service.get_suggestions(prefix=q)
    return AutocompleteResponseSchema(suggestions=suggestions)

@router.post("/search/geo", response_model=SearchResponseSchema, status_code=status.HTTP_200_OK)
async def geo_search(
    payload: GeoSearchRequestSchema,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> SearchResponseSchema:
    # Ensure either radius center or bounding box is supplied
    is_radius = (payload.latitude is not None and payload.longitude is not None and payload.radius_km is not None)
    is_bbox = (payload.min_latitude is not None and payload.max_latitude is not None and 
               payload.min_longitude is not None and payload.max_longitude is not None)
    
    if not is_radius and not is_bbox:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Must supply center point with radius (latitude, longitude, radius_km) or bounding coordinates (min_latitude, max_latitude, min_longitude, max_longitude)."
        )
        
    service = SearchAssetsService(db)
    res = await service.search(
        latitude=payload.latitude,
        longitude=payload.longitude,
        radius_km=payload.radius_km,
        min_latitude=payload.min_latitude,
        max_latitude=payload.max_latitude,
        min_longitude=payload.min_longitude,
        max_longitude=payload.max_longitude,
        page=payload.page,
        size=payload.size,
        current_user=current_user
    )
    return SearchResponseSchema.model_validate(res)

@router.get("/search/related/{asset_id}", response_model=List[RelatedAssetResponseSchema], status_code=status.HTTP_200_OK)
async def related_content(
    asset_id: uuid.UUID,
    limit: int = Query(default=5, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> List[RelatedAssetResponseSchema]:
    service = RelatedContentService(db)
    results = await service.get_related_assets(
        asset_id=asset_id,
        limit=limit,
        current_user=current_user
    )
    return [RelatedAssetResponseSchema.model_validate(r) for r in results]

@router.post("/search/click", status_code=status.HTTP_200_OK)
async def click_analytics(
    payload: SearchClickRequestSchema,
    db: AsyncSession = Depends(get_db)
):
    service = SearchAnalyticsService(db)
    await service.log_click(
        query_id=payload.query_id,
        clicked_id=payload.clicked_id,
        clicked_type=payload.clicked_type,
        position=payload.position
    )
    return {"status": "success", "message": "Search result click registered."}

@router.post("/search/reindex", status_code=status.HTTP_202_ACCEPTED)
async def trigger_full_reindex(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("admin.access"))
):
    service = IndexSynchronizationService(db)
    job = await service.sync_all()
    return {
        "status": "reindex_triggered",
        "job_id": str(job.id),
        "job_status": job.status
    }
