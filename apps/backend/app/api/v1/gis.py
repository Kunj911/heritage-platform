import uuid
import time
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, status, Query, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.api.dependencies import require_permission, get_current_user
from sqlalchemy import and_, func
from app.api.v1.search import get_optional_current_user
from app.models.auth import User
from app.models.gis import ProtectedZone, Geofence, MapLayer, SpatialEvent
from app.schemas.gis import (
    ProtectedZoneCreateSchema,
    ProtectedZoneResponseSchema,
    GeofenceCreateSchema,
    GeofenceResponseSchema,
    RadiusSearchRequestSchema,
    RadiusSearchResponseItemSchema,
    BoundingBoxRequestSchema,
    BoundingBoxResponseItemSchema,
    ClusterResponseSchema,
    LayerResponseSchema,
    GeofenceCheckRequestSchema,
    GeofenceTriggerEventSchema
)
from app.services.gis import (
    check_zone_manage_permission,
    check_geofence_manage_permission,
    RadiusSearchService,
    BoundingBoxSearchService,
    ClusterService,
    ProtectedZoneService,
    GeofenceService,
    SpatialAnalyticsService
)
from app.services.gis_worker import evaluate_geofences_worker

router = APIRouter(tags=["GIS & Geospatial"])

# --- PROTECTED ZONES ENDPOINTS ---

@router.post("/protected-zones", response_model=ProtectedZoneResponseSchema, status_code=status.HTTP_201_CREATED)
async def create_protected_zone(
    payload: ProtectedZoneCreateSchema,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("zone.manage"))
) -> ProtectedZoneResponseSchema:
    if not check_zone_manage_permission(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only moderators and administrators can manage protected zones."
        )
    service = ProtectedZoneService(db)
    zone = await service.create_zone(
        name=payload.name,
        zone_type=payload.zone_type,
        wkt_geometry=payload.wkt_geometry,
        description=payload.description,
        status=payload.status,
        creator_email=current_user.email
    )
    
    # Audit log
    from app.models.auth import AuditEvent
    db.add(AuditEvent(
        id=uuid.uuid4(),
        actor=current_user.email,
        event="protected_zone_created",
        metadata_json={"zone_id": str(zone.id), "name": zone.name}
    ))
    await db.commit()
    
    # Convert geom representation (which is a Geoalchemy2 object or raw string) to WKT for response schema
    return ProtectedZoneResponseSchema(
        id=zone.id,
        name=zone.name,
        zone_type=zone.zone_type,
        geometry=payload.wkt_geometry,
        description=zone.description,
        status=zone.status,
        created_at=zone.created_at
    )

@router.get("/protected-zones", response_model=List[ProtectedZoneResponseSchema], status_code=status.HTTP_200_OK)
async def list_protected_zones(
    zone_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
) -> List[ProtectedZoneResponseSchema]:
    service = ProtectedZoneService(db)
    zones = await service.list_zones(zone_type=zone_type)
    
    results = []
    for z in zones:
        # SQLite stores geometry directly as text/WKT; PostGIS requires ST_AsText query to extract
        if isinstance(z.geometry, str):
            wkt = z.geometry
        else:
            # Query geometry string in PostGIS
            exec_wkt = await db.execute(select(func.ST_AsText(z.geometry)))
            wkt = exec_wkt.scalar() or ""

        results.append(ProtectedZoneResponseSchema(
            id=z.id,
            name=z.name,
            zone_type=z.zone_type,
            geometry=wkt,
            description=z.description,
            status=z.status,
            created_at=z.created_at
        ))
    return results

@router.get("/protected-zones/{id}", response_model=ProtectedZoneResponseSchema, status_code=status.HTTP_200_OK)
async def get_protected_zone(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
) -> ProtectedZoneResponseSchema:
    service = ProtectedZoneService(db)
    zone = await service.get_zone(id)
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Protected zone not found")
        
    if isinstance(zone.geometry, str):
        wkt = zone.geometry
    else:
        exec_wkt = await db.execute(select(func.ST_AsText(zone.geometry)))
        wkt = exec_wkt.scalar() or ""

    return ProtectedZoneResponseSchema(
        id=zone.id,
        name=zone.name,
        zone_type=zone.zone_type,
        geometry=wkt,
        description=zone.description,
        status=zone.status,
        created_at=zone.created_at
    )

@router.patch("/protected-zones/{id}", response_model=ProtectedZoneResponseSchema, status_code=status.HTTP_200_OK)
async def update_protected_zone(
    id: uuid.UUID,
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("zone.manage"))
) -> ProtectedZoneResponseSchema:
    if not check_zone_manage_permission(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only moderators and administrators can manage protected zones."
        )
    service = ProtectedZoneService(db)
    zone = await service.get_zone(id)
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Protected zone not found")

    if "name" in payload:
        zone.name = payload["name"]
    if "zone_type" in payload:
        zone.zone_type = payload["zone_type"]
    if "description" in payload:
        zone.description = payload["description"]
    if "status" in payload:
        zone.status = payload["status"]
    if "wkt_geometry" in payload:
        wkt_val = payload["wkt_geometry"]
        from app.core.config import settings
        from sqlalchemy import func
        if "sqlite" in settings.DATABASE_URL:
            zone.geometry = wkt_val
        else:
            zone.geometry = func.ST_GeomFromText(wkt_val, 4326)

    zone.updated_by = current_user.email
    
    # Audit log
    from app.models.auth import AuditEvent
    db.add(AuditEvent(
        id=uuid.uuid4(),
        actor=current_user.email,
        event="protected_zone_updated",
        metadata_json={"zone_id": str(zone.id)}
    ))
    
    await db.commit()
    
    if isinstance(zone.geometry, str):
        wkt = zone.geometry
    else:
        exec_wkt = await db.execute(select(func.ST_AsText(zone.geometry)))
        wkt = exec_wkt.scalar() or ""

    return ProtectedZoneResponseSchema(
        id=zone.id,
        name=zone.name,
        zone_type=zone.zone_type,
        geometry=wkt,
        description=zone.description,
        status=zone.status,
        created_at=zone.created_at
    )


# --- MAPS ENDPOINTS ---

@router.post("/maps/radius-search", response_model=List[RadiusSearchResponseItemSchema], status_code=status.HTTP_200_OK)
async def map_radius_search(
    payload: RadiusSearchRequestSchema,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> List[RadiusSearchResponseItemSchema]:
    start_time = time.time()
    service = RadiusSearchService(db)
    results = await service.search_nearby(
        latitude=payload.latitude,
        longitude=payload.longitude,
        radius_meters=payload.radius_meters,
        current_user=current_user
    )
    
    # Log spatial analytics log
    duration_ms = int((time.time() - start_time) * 1000)
    analytics = SpatialAnalyticsService(db)
    await analytics.log_event(
        event_type="radius_search",
        coordinates_dict={"latitude": payload.latitude, "longitude": payload.longitude, "radius_meters": payload.radius_meters},
        result_count=len(results),
        response_time_ms=duration_ms,
        user_id=current_user.id if current_user else None
    )
    
    return [RadiusSearchResponseItemSchema.model_validate(r) for r in results]

@router.post("/maps/bounding-box", response_model=List[BoundingBoxResponseItemSchema], status_code=status.HTTP_200_OK)
async def map_bounding_box_search(
    payload: BoundingBoxRequestSchema,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> List[BoundingBoxResponseItemSchema]:
    start_time = time.time()
    service = BoundingBoxSearchService(db)
    results = await service.search_viewport(
        north=payload.north,
        south=payload.south,
        east=payload.east,
        west=payload.west,
        current_user=current_user
    )
    
    # Log spatial analytics log
    duration_ms = int((time.time() - start_time) * 1000)
    analytics = SpatialAnalyticsService(db)
    await analytics.log_event(
        event_type="bounding_box_search",
        coordinates_dict={"north": payload.north, "south": payload.south, "east": payload.east, "west": payload.west},
        result_count=len(results),
        response_time_ms=duration_ms,
        user_id=current_user.id if current_user else None
    )

    return [BoundingBoxResponseItemSchema.model_validate(r) for r in results]

@router.get("/maps/clusters", response_model=List[ClusterResponseSchema], status_code=status.HTTP_200_OK)
async def map_clusters(
    zoom: int = Query(..., ge=0, le=20),
    north: Optional[float] = Query(None),
    south: Optional[float] = Query(None),
    east: Optional[float] = Query(None),
    west: Optional[float] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> List[ClusterResponseSchema]:
    start_time = time.time()
    service = ClusterService(db)
    results = await service.get_clusters(
        zoom_level=zoom,
        north=north,
        south=south,
        east=east,
        west=west,
        current_user=current_user
    )

    # Log analytics
    duration_ms = int((time.time() - start_time) * 1000)
    analytics = SpatialAnalyticsService(db)
    await analytics.log_event(
        event_type="cluster_request",
        coordinates_dict={"zoom": zoom, "north": north, "south": south, "east": east, "west": west},
        result_count=len(results),
        response_time_ms=duration_ms,
        user_id=current_user.id if current_user else None
    )

    return [ClusterResponseSchema.model_validate(c) for c in results]

@router.get("/maps/layers", response_model=List[LayerResponseSchema], status_code=status.HTTP_200_OK)
async def map_layers(
    db: AsyncSession = Depends(get_db)
) -> List[LayerResponseSchema]:
    res = await db.execute(select(MapLayer).where(MapLayer.deleted_at.is_(None)))
    layers = list(res.scalars().all())
    
    # Auto-seed default map layers if empty
    if not layers:
        defaults = [
            ("Heritage Assets", "assets", {"color": "#FF5733", "opacity": 0.8}),
            ("Intangible Heritage", "intangible", {"color": "#33FF57", "opacity": 0.7}),
            ("Protected Zones", "zones", {"color": "#3357FF", "opacity": 0.5}),
            ("Administrative Boundaries", "boundaries", {"color": "#900C3F", "opacity": 0.9}),
            ("Future Tourism Layers", "tourism", {"color": "#FFC300", "opacity": 0.6})
        ]
        layers = []
        for name, l_type, config in defaults:
            layer = MapLayer(
                id=uuid.uuid4(),
                name=name,
                layer_type=l_type,
                visibility=True,
                configuration=config
            )
            db.add(layer)
            layers.append(layer)
        await db.commit()

    return [LayerResponseSchema.model_validate(l) for l in layers]

@router.get("/maps/nearby", status_code=status.HTTP_200_OK)
async def map_nearby_discovery(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_meters: float = Query(default=10000.0, gt=0),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> Dict[str, Any]:
    start_time = time.time()
    
    # 1. Fetch nearby heritage assets
    search_service = RadiusSearchService(db)
    nearby_heritage = await search_service.search_nearby(
        latitude=latitude,
        longitude=longitude,
        radius_meters=radius_meters,
        current_user=current_user
    )

    # 2. Extract asset IDs for related items matching
    nearby_asset_ids = [uuid.UUID(h["asset"]["id"]) for h in nearby_heritage]
    
    # 3. Fetch nearby media assets linked to these assets
    nearby_media = []
    if nearby_asset_ids:
        from app.models.media import MediaRelationship, MediaAsset
        from sqlalchemy.orm import selectinload
        media_stmt = select(MediaRelationship).where(
            and_(
                MediaRelationship.linked_id.in_(nearby_asset_ids),
                MediaRelationship.linked_type == "heritage_asset"
            )
        ).options(selectinload(MediaRelationship.media_asset))
        
        exec_media = await db.execute(media_stmt)
        rels = exec_media.scalars().all()
        for r in rels:
            if r.media_asset and r.media_asset.deleted_at is None:
                nearby_media.append({
                    "id": str(r.media_asset.id),
                    "title": r.media_asset.title,
                    "media_type": r.media_asset.media_type,
                    "linked_asset_id": str(r.linked_id)
                })

    # Log analytics event
    duration_ms = int((time.time() - start_time) * 1000)
    analytics = SpatialAnalyticsService(db)
    await analytics.log_event(
        event_type="nearby_discovery",
        coordinates_dict={"latitude": latitude, "longitude": longitude, "radius_meters": radius_meters},
        result_count=len(nearby_heritage),
        response_time_ms=duration_ms,
        user_id=current_user.id if current_user else None
    )

    # Rank results: nearby_heritage sorted already by distance
    return {
        "heritage_assets": nearby_heritage,
        "media_assets": nearby_media,
        "collections": [], # Empty list fallback for future collections mapping
        "events": []       # Empty list fallback for future events mapping
    }


# --- GEOFENCES ENDPOINTS ---

@router.post("/geofences", response_model=GeofenceResponseSchema, status_code=status.HTTP_201_CREATED)
async def create_geofence(
    payload: GeofenceCreateSchema,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("geofence.manage"))
) -> GeofenceResponseSchema:
    if not check_geofence_manage_permission(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Platform Administrators can manage geofences."
        )
        
    service = GeofenceService(db)
    fence = await service.create_geofence(
        name=payload.name,
        heritage_asset_id=payload.heritage_asset_id,
        latitude=payload.latitude,
        longitude=payload.longitude,
        radius_meters=payload.radius_meters,
        trigger_type=payload.trigger_type,
        creator_email=current_user.email
    )
    
    # Audit log
    from app.models.auth import AuditEvent
    db.add(AuditEvent(
        id=uuid.uuid4(),
        actor=current_user.email,
        event="geofence_created",
        metadata_json={"geofence_id": str(fence.id), "name": fence.name}
    ))
    await db.commit()
    
    return GeofenceResponseSchema.model_validate(fence)

@router.get("/geofences", response_model=List[GeofenceResponseSchema], status_code=status.HTTP_200_OK)
async def list_geofences(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("geofence.manage"))
) -> List[GeofenceResponseSchema]:
    if not check_geofence_manage_permission(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Platform Administrators can manage geofences."
        )
    service = GeofenceService(db)
    fences = await service.list_geofences()
    return [GeofenceResponseSchema.model_validate(f) for f in fences]

@router.post("/geofences/check", response_model=List[GeofenceTriggerEventSchema], status_code=status.HTTP_200_OK)
async def evaluate_geofences(
    payload: GeofenceCheckRequestSchema,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
) -> List[GeofenceTriggerEventSchema]:
    events = await evaluate_geofences_worker(
        db=db,
        latitude=payload.latitude,
        longitude=payload.longitude,
        previous_inside_fences=payload.previous_inside_fences,
        user_id=current_user.id if current_user else None,
        actor_email=current_user.email if current_user else "guest@heritage.org"
    )
    return [GeofenceTriggerEventSchema.model_validate(e) for e in events]
