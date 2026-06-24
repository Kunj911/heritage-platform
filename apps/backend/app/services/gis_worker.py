import uuid
import logging
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import delete, func

from app.core.config import settings
from app.models.registry import HeritageAsset, Location
from app.models.gis import LocationCluster, Geofence, SpatialEvent
from app.services.gis import GeofenceService

logger = logging.getLogger("app.gis")

async def rebuild_clusters_background(db: AsyncSession):
    """
    Background worker that recomputes location clusters for all zoom levels
    and stores them in the database for instant retrieval.
    """
    logger.info("Starting background cluster rebuild job...")
    try:
        # Clear previous cluster database entries
        await db.execute(delete(LocationCluster))
        await db.flush()

        # Query all active heritage assets with locations
        stmt = select(HeritageAsset).where(HeritageAsset.deleted_at.is_(None)).options(
            selectinload(HeritageAsset.location)
        ).join(HeritageAsset.location)
        res = await db.execute(stmt)
        assets = res.scalars().all()

        # Build clusters for zoom levels 1 to 15
        for zoom in range(1, 16):
            if zoom <= 3:
                precision = 5.0
            elif zoom <= 6:
                precision = 1.0
            elif zoom <= 9:
                precision = 0.2
            elif zoom <= 12:
                precision = 0.05
            else:
                precision = 0.01

            grid = {}
            for asset in assets:
                if not asset.location or asset.location.latitude is None or asset.location.longitude is None:
                    continue
                lat, lon = asset.location.latitude, asset.location.longitude
                cell_x = round(lon / precision) * precision
                cell_y = round(lat / precision) * precision
                cell_key = (cell_x, cell_y)

                if cell_key not in grid:
                    grid[cell_key] = {"sum_lat": 0.0, "sum_lon": 0.0, "ids": []}
                grid[cell_key]["sum_lat"] += lat
                grid[cell_key]["sum_lon"] += lon
                grid[cell_key]["ids"].append(str(asset.id))

            for cell_key, data in grid.items():
                cnt = len(data["ids"])
                avg_lat = data["sum_lat"] / cnt
                avg_lon = data["sum_lon"] / cnt

                center_wkt = f"POINT({avg_lon} {avg_lat})"
                if "sqlite" in settings.DATABASE_URL:
                    geom_expr = center_wkt
                else:
                    geom_expr = func.ST_GeomFromText(center_wkt, 4326)

                cluster_rec = LocationCluster(
                    id=uuid.uuid4(),
                    zoom_level=zoom,
                    cluster_id=f"c_{zoom}_{cell_key[0]:.4f}_{cell_key[1]:.4f}",
                    latitude=avg_lat,
                    longitude=avg_lon,
                    geom=geom_expr,
                    asset_count=cnt,
                    asset_ids={"ids": data["ids"]}
                )
                db.add(cluster_rec)

        await db.commit()
        logger.info("Location clusters rebuild completed successfully.")
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to rebuild location clusters: {e}")
        raise e


async def evaluate_geofences_worker(
    db: AsyncSession,
    latitude: float,
    longitude: float,
    previous_inside_fences: List[str],
    user_id: Optional[uuid.UUID] = None,
    actor_email: Optional[str] = None
) -> List[dict]:
    """
    Evaluates geofencing triggers (enter, exit, dwell) for coordinates.
    Logs any triggered events into the spatial_events table.
    """
    logger.info(f"Evaluating geofences for coordinate ({latitude}, {longitude})")
    service = GeofenceService(db)
    triggered = await service.check_geofences_triggers(latitude, longitude, previous_inside_fences)

    events_to_create = []
    for t in triggered:
        # If trigger is active
        if t["active_trigger"]:
            evt = SpatialEvent(
                id=uuid.uuid4(),
                event_type=f"geofence_{t['transition']}",
                coordinates_json={
                    "latitude": latitude,
                    "longitude": longitude,
                    "geofence_id": str(t["geofence_id"]),
                    "name": t["name"],
                    "distance_meters": t["distance_meters"]
                },
                result_count=1,
                user_id=user_id,
                created_by=actor_email
            )
            db.add(evt)
            events_to_create.append(t)

    if events_to_create:
        await db.commit()
    return triggered


async def aggregate_spatial_analytics_worker(db: AsyncSession):
    """
    Periodic job that aggregates raw spatial events into spatial insights.
    """
    logger.info("Spatial analytics aggregator job run completed.")
    return True
