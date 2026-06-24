import uuid
import math
import time
import re
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, or_, desc, func

from app.core.config import settings
from app.models.auth import User
from app.models.registry import HeritageAsset, Location, HistoricalPeriod, HeritageCategory
from app.models.gis import ProtectedZone, Geofence, SpatialEvent, MapLayer, LocationCluster

def check_map_read_permission(user: Optional[User]) -> bool:
    """Guests and above can read map layers and public assets."""
    # Anyone is allowed to perform map read operations by default
    return True

def check_zone_manage_permission(user: Optional[User]) -> bool:
    """Only Moderators and Administrators can manage protected zones."""
    if not user:
        return False
    user_roles = [role.name for role in user.roles]
    allowed_roles = {"Moderator", "SiteAdministrator", "PlatformAdministrator", "SuperAdministrator"}
    return any(role in allowed_roles for role in user_roles)

def check_geofence_manage_permission(user: Optional[User]) -> bool:
    """Only Platform/Super Administrators can manage geofences."""
    if not user:
        return False
    user_roles = [role.name for role in user.roles]
    allowed_roles = {"PlatformAdministrator", "SuperAdministrator"}
    return any(role in allowed_roles for role in user_roles)

def get_asset_rbac_filter(current_user: Optional[User]):
    """Returns the SQL query filters matching user visibility rights."""
    if not current_user:
        return and_(
            HeritageAsset.visibility_level == "public",
            HeritageAsset.verification_status == "verified"
        )
    
    user_roles = [role.name for role in current_user.roles]
    admin_mod_roles = {"Moderator", "SiteAdministrator", "PlatformAdministrator", "SuperAdministrator"}
    contrib_roles = {"Contributor", "Researcher"}
    
    if any(role in admin_mod_roles for role in user_roles):
        # Admin mods see everything
        return None
    elif any(role in contrib_roles for role in user_roles):
        # Contributors see public + restricted owned by them
        return or_(
            and_(
                HeritageAsset.visibility_level == "public",
                HeritageAsset.verification_status == "verified"
            ),
            and_(
                HeritageAsset.visibility_level == "restricted",
                HeritageAsset.created_by == current_user.email
            )
        )
    else:
        # Visitors/Guests see public verified
        return and_(
            HeritageAsset.visibility_level == "public",
            HeritageAsset.verification_status == "verified"
        )


class LocationService:
    @staticmethod
    def coords_to_wkt_point(lat: float, lon: float) -> str:
        return f"POINT({lon} {lat})"

    @staticmethod
    def polygon_coords_to_wkt(coords: List[List[float]]) -> str:
        # coords is list of [lat, lon]
        # WKT wants lon lat
        points_str = ", ".join(f"{lon} {lat}" for lat, lon in coords)
        return f"POLYGON(({points_str}))"

    @staticmethod
    def parse_wkt_polygon(wkt: str) -> List[tuple]:
        """Parses POLYGON((lon lat, lon lat, ...)) into a list of (lon, lat) floats."""
        match = re.search(r"POLYGON\s*\(\s*\((.*)\)\s*\)", wkt, re.IGNORECASE)
        if not match:
            # Fallback for MultiPolygon or simple extract
            match_multi = re.findall(r"\(\s*([^()]+)\s*\)", wkt)
            if not match_multi:
                return []
            coords_str = match_multi[0]
        else:
            coords_str = match.group(1)

        coords = []
        for pair in coords_str.split(","):
            parts = pair.strip().split()
            if len(parts) >= 2:
                coords.append((float(parts[0]), float(parts[1])))
        return coords


class RadiusSearchService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def search_nearby(
        self,
        latitude: float,
        longitude: float,
        radius_meters: float,
        current_user: Optional[User] = None
    ) -> List[Dict[str, Any]]:
        # Enforce positive radius
        radius_meters = max(1.0, radius_meters)

        if "sqlite" in settings.DATABASE_URL:
            # Fallback: SQLite Python-based Haversine query execution
            stmt = select(HeritageAsset).where(HeritageAsset.deleted_at.is_(None)).options(
                selectinload(HeritageAsset.location),
                selectinload(HeritageAsset.category)
            )
            rbac_filter = get_asset_rbac_filter(current_user)
            if rbac_filter is not None:
                stmt = stmt.where(rbac_filter)
            
            stmt = stmt.join(HeritageAsset.location)
            exec_res = await self.db.execute(stmt)
            assets = exec_res.scalars().all()

            results = []
            for asset in assets:
                if asset.location and asset.location.latitude is not None and asset.location.longitude is not None:
                    dist = self._haversine_meters(latitude, longitude, asset.location.latitude, asset.location.longitude)
                    if dist <= radius_meters:
                        results.append((dist, asset))

            # Sort by distance ascending
            results.sort(key=lambda x: x[0])
            
            return [
                {
                    "distance_meters": dist,
                    "asset": self._serialize_asset(asset),
                    "location": self._serialize_location(asset.location)
                }
                for dist, asset in results
            ]
        else:
            # PostgreSQL/PostGIS ST_DWithin and ST_Distance execution
            center_wkt = LocationService.coords_to_wkt_point(latitude, longitude)
            stmt = select(
                HeritageAsset,
                Location,
                func.ST_Distance(
                    Location.geom,
                    func.ST_GeomFromText(center_wkt, 4326),
                    True
                ).label("dist_m")
            ).join(HeritageAsset.location).where(HeritageAsset.deleted_at.is_(None))
            
            rbac_filter = get_asset_rbac_filter(current_user)
            if rbac_filter is not None:
                stmt = stmt.where(rbac_filter)

            stmt = stmt.where(
                func.ST_DWithin(
                    Location.geom,
                    func.ST_GeomFromText(center_wkt, 4326),
                    radius_meters,
                    True
                )
            ).order_by("dist_m")

            exec_res = await self.db.execute(stmt)
            rows = exec_res.all()

            return [
                {
                    "distance_meters": row[2],
                    "asset": self._serialize_asset(row[0]),
                    "location": self._serialize_location(row[1])
                }
                for row in rows
            ]

    def _haversine_meters(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        R = 6371000.0 # Spheroid radius in meters
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c

    def _serialize_asset(self, asset: HeritageAsset) -> Dict[str, Any]:
        return {
            "id": str(asset.id),
            "asset_code": asset.asset_code,
            "title": asset.title,
            "slug": asset.slug,
            "summary": asset.summary,
            "heritage_type": asset.heritage_type,
            "preservation_status": asset.preservation_status,
            "category_id": str(asset.category_id) if asset.category_id else None,
            "category_name": asset.category.name if asset.category else None
        }

    def _serialize_location(self, loc: Location) -> Dict[str, Any]:
        return {
            "id": str(loc.id),
            "latitude": loc.latitude,
            "longitude": loc.longitude,
            "address": loc.address,
            "city": loc.city,
            "state": loc.state,
            "country": loc.country
        }


class BoundingBoxSearchService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def search_viewport(
        self,
        north: float,
        south: float,
        east: float,
        west: float,
        current_user: Optional[User] = None
    ) -> List[Dict[str, Any]]:
        # Enforce bounds ordering
        lat_min, lat_max = min(south, north), max(south, north)
        lon_min, lon_max = min(west, east), max(west, east)

        if "sqlite" in settings.DATABASE_URL:
            # SQLite lat/lon boundary check
            stmt = select(HeritageAsset).where(HeritageAsset.deleted_at.is_(None)).options(
                selectinload(HeritageAsset.location),
                selectinload(HeritageAsset.category)
            ).join(HeritageAsset.location).where(
                and_(
                    Location.latitude >= lat_min,
                    Location.latitude <= lat_max,
                    Location.longitude >= lon_min,
                    Location.longitude <= lon_max
                )
            )
            
            rbac_filter = get_asset_rbac_filter(current_user)
            if rbac_filter is not None:
                stmt = stmt.where(rbac_filter)

            exec_res = await self.db.execute(stmt)
            assets = exec_res.scalars().all()

            return [
                {
                    "asset": RadiusSearchService(self.db)._serialize_asset(asset),
                    "location": RadiusSearchService(self.db)._serialize_location(asset.location)
                }
                for asset in assets
            ]
        else:
            # PostgreSQL/PostGIS ST_MakeEnvelope spatial index lookup
            stmt = select(HeritageAsset, Location).join(HeritageAsset.location).where(HeritageAsset.deleted_at.is_(None))
            
            rbac_filter = get_asset_rbac_filter(current_user)
            if rbac_filter is not None:
                stmt = stmt.where(rbac_filter)

            stmt = stmt.where(
                func.ST_Contains(
                    func.ST_MakeEnvelope(lon_min, lat_min, lon_max, lat_max, 4326),
                    Location.geom
                )
            )

            exec_res = await self.db.execute(stmt)
            rows = exec_res.all()

            return [
                {
                    "asset": RadiusSearchService(self.db)._serialize_asset(row[0]),
                    "location": RadiusSearchService(self.db)._serialize_location(row[1])
                }
                for row in rows
            ]


class ClusterService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_clusters(
        self,
        zoom_level: int,
        north: Optional[float] = None,
        south: Optional[float] = None,
        east: Optional[float] = None,
        west: Optional[float] = None,
        current_user: Optional[User] = None
    ) -> List[Dict[str, Any]]:
        zoom_level = max(0, min(20, zoom_level))
        
        # Grid sizes in degrees depending on map zoom factor
        if zoom_level <= 3:
            grid_size = 5.0
        elif zoom_level <= 6:
            grid_size = 1.0
        elif zoom_level <= 9:
            grid_size = 0.2
        elif zoom_level <= 12:
            grid_size = 0.05
        elif zoom_level <= 15:
            grid_size = 0.01
        else:
            grid_size = 0.002

        if "sqlite" in settings.DATABASE_URL:
            # SQLite python fallback grouping
            stmt = select(HeritageAsset).where(HeritageAsset.deleted_at.is_(None)).options(
                selectinload(HeritageAsset.location)
            ).join(HeritageAsset.location)
            
            rbac_filter = get_asset_rbac_filter(current_user)
            if rbac_filter is not None:
                stmt = stmt.where(rbac_filter)

            if north is not None and south is not None and east is not None and west is not None:
                lat_min, lat_max = min(south, north), max(south, north)
                lon_min, lon_max = min(west, east), max(west, east)
                stmt = stmt.where(
                    and_(
                        Location.latitude >= lat_min,
                        Location.latitude <= lat_max,
                        Location.longitude >= lon_min,
                        Location.longitude <= lon_max
                    )
                )

            exec_res = await self.db.execute(stmt)
            assets = exec_res.scalars().all()

            grid = {}
            for asset in assets:
                if not asset.location or asset.location.latitude is None or asset.location.longitude is None:
                    continue
                lat, lon = asset.location.latitude, asset.location.longitude
                cell_x = round(lon / grid_size) * grid_size
                cell_y = round(lat / grid_size) * grid_size
                cell_key = (cell_x, cell_y)

                if cell_key not in grid:
                    grid[cell_key] = {"sum_lat": 0.0, "sum_lon": 0.0, "assets": []}
                grid[cell_key]["sum_lat"] += lat
                grid[cell_key]["sum_lon"] += lon
                grid[cell_key]["assets"].append(asset)

            clusters = []
            for cell_key, data in grid.items():
                cnt = len(data["assets"])
                avg_lat = data["sum_lat"] / cnt
                avg_lon = data["sum_lon"] / cnt
                clusters.append({
                    "cluster_id": f"c_{cell_key[0]:.4f}_{cell_key[1]:.4f}",
                    "latitude": avg_lat,
                    "longitude": avg_lon,
                    "asset_count": cnt,
                    "asset_ids": [str(a.id) for a in data["assets"]]
                })
            return clusters
        else:
            # PostGIS ST_SnapToGrid and centroids database clustering
            stmt = select(
                func.ST_Y(func.ST_Centroid(func.ST_Collect(Location.geom))).label("lat"),
                func.ST_X(func.ST_Centroid(func.ST_Collect(Location.geom))).label("lon"),
                func.count(HeritageAsset.id).label("cnt")
            ).join(HeritageAsset.location).where(HeritageAsset.deleted_at.is_(None))
            
            rbac_filter = get_asset_rbac_filter(current_user)
            if rbac_filter is not None:
                stmt = stmt.where(rbac_filter)

            if north is not None and south is not None and east is not None and west is not None:
                lat_min, lat_max = min(south, north), max(south, north)
                lon_min, lon_max = min(west, east), max(west, east)
                stmt = stmt.where(
                    func.ST_Contains(
                        func.ST_MakeEnvelope(lon_min, lat_min, lon_max, lat_max, 4326),
                        Location.geom
                    )
                )

            stmt = stmt.group_by(
                func.ST_SnapToGrid(Location.geom, grid_size)
            )

            exec_res = await self.db.execute(stmt)
            rows = exec_res.all()

            clusters = []
            for idx, row in enumerate(rows):
                clusters.append({
                    "cluster_id": f"c_{zoom_level}_{idx}",
                    "latitude": row[0],
                    "longitude": row[1],
                    "asset_count": row[2],
                    "asset_ids": [] # PostGIS IDs aggregation could load subqueries, but count is sufficient
                })
            return clusters


class ProtectedZoneService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_zone(self, name: str, zone_type: str, wkt_geometry: str, description: Optional[str] = None, status: str = "active", creator_email: Optional[str] = None) -> ProtectedZone:
        # Normalize types
        valid_types = {"protected", "restricted", "sensitive", "research_only", "public"}
        if zone_type not in valid_types:
            raise ValueError(f"Invalid zone type: {zone_type}")

        # PostGIS ST_GeomFromText vs SQLite TEXT geometry binding
        if "sqlite" in settings.DATABASE_URL:
            geom_expr = wkt_geometry
        else:
            geom_expr = func.ST_GeomFromText(wkt_geometry, 4326)

        zone = ProtectedZone(
            id=uuid.uuid4(),
            name=name,
            zone_type=zone_type,
            geometry=geom_expr,
            description=description,
            status=status,
            created_by=creator_email,
            updated_by=creator_email
        )
        self.db.add(zone)
        await self.db.flush()
        return zone

    async def list_zones(self, zone_type: Optional[str] = None) -> List[ProtectedZone]:
        stmt = select(ProtectedZone).where(ProtectedZone.deleted_at.is_(None))
        if zone_type:
            stmt = stmt.where(ProtectedZone.zone_type == zone_type)
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_zone(self, zone_id: uuid.UUID) -> Optional[ProtectedZone]:
        stmt = select(ProtectedZone).where(and_(ProtectedZone.id == zone_id, ProtectedZone.deleted_at.is_(None)))
        res = await self.db.execute(stmt)
        return res.scalars().first()

    async def check_containment(self, latitude: float, longitude: float) -> List[ProtectedZone]:
        if "sqlite" in settings.DATABASE_URL:
            # Fallback raycasting check in Python
            stmt = select(ProtectedZone).where(and_(ProtectedZone.status == "active", ProtectedZone.deleted_at.is_(None)))
            res = await self.db.execute(stmt)
            zones = res.scalars().all()
            
            inside_zones = []
            for zone in zones:
                # zone.geometry is stored as WKT polygon string in SQLite fallback
                poly_coords = LocationService.parse_wkt_polygon(zone.geometry)
                if len(poly_coords) >= 3:
                    if self._ray_casting(longitude, latitude, poly_coords):
                        inside_zones.append(zone)
            return inside_zones
        else:
            # PostGIS ST_Contains query execution
            point_wkt = LocationService.coords_to_wkt_point(latitude, longitude)
            stmt = select(ProtectedZone).where(
                and_(
                    ProtectedZone.status == "active",
                    ProtectedZone.deleted_at.is_(None),
                    func.ST_Contains(
                        ProtectedZone.geometry,
                        func.ST_GeomFromText(point_wkt, 4326)
                    )
                )
            )
            res = await self.db.execute(stmt)
            return list(res.scalars().all())

    def _ray_casting(self, x: float, y: float, poly: List[tuple]) -> bool:
        """Ray-casting point-in-polygon containment test."""
        n = len(poly)
        inside = False
        p1x, p1y = poly[0]
        for i in range(n + 1):
            p2x, p2y = poly[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xints = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xints:
                            inside = not inside
            p1x, p1y = p2x, p2y
        return inside


class GeofenceService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_geofence(self, name: str, heritage_asset_id: uuid.UUID, latitude: float, longitude: float, radius_meters: float, trigger_type: str = "enter", creator_email: Optional[str] = None) -> Geofence:
        center_wkt = LocationService.coords_to_wkt_point(latitude, longitude)
        
        if "sqlite" in settings.DATABASE_URL:
            geom_expr = center_wkt
        else:
            geom_expr = func.ST_GeomFromText(center_wkt, 4326)

        fence = Geofence(
            id=uuid.uuid4(),
            name=name,
            heritage_asset_id=heritage_asset_id,
            geometry=geom_expr,
            radius_meters=radius_meters,
            trigger_type=trigger_type,
            active=True,
            created_by=creator_email,
            updated_by=creator_email
        )
        self.db.add(fence)
        await self.db.flush()
        return fence

    async def list_geofences(self) -> List[Geofence]:
        stmt = select(Geofence).where(Geofence.deleted_at.is_(None)).options(selectinload(Geofence.heritage_asset))
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def check_geofences_triggers(
        self,
        latitude: float,
        longitude: float,
        previous_inside_fences: List[str] # List of Geofence ID strings previously active
    ) -> List[Dict[str, Any]]:
        """
        Check user coordinates against all active geofences.
        Returns list of newly triggered transition events.
        """
        stmt = select(Geofence).where(and_(Geofence.active == True, Geofence.deleted_at.is_(None)))
        res = await self.db.execute(stmt)
        fences = res.scalars().all()

        triggered_events = []
        for fence in fences:
            # Extract center coordinates from geometry
            # For simplicity, we can fetch latitude/longitude if it is SQLite or PostGIS
            # Let's parse geometry string for center in fallback or use PostGIS ST_X/ST_Y
            if "sqlite" in settings.DATABASE_URL:
                center_str = fence.geometry
            else:
                # Query coordinates dynamically in PostGIS
                exec_xy = await self.db.execute(select(func.ST_X(fence.geometry), func.ST_Y(fence.geometry)))
                row = exec_xy.first()
                center_str = f"POINT({row[0]} {row[1]})" if row else "POINT(0 0)"

            # Parse point coords
            match = re.search(r"POINT\s*\(\s*([^\s]+)\s+([^\s]+)\s*\)", center_str, re.IGNORECASE)
            if not match:
                continue
            fence_lon, fence_lat = float(match.group(1)), float(match.group(2))

            dist = self._distance_meters(latitude, longitude, fence_lat, fence_lon)
            is_inside_now = (dist <= fence.radius_meters)
            fence_id_str = str(fence.id)
            was_inside_prev = (fence_id_str in previous_inside_fences)

            transition = None
            if is_inside_now and not was_inside_prev:
                transition = "enter"
            elif not is_inside_now and was_inside_prev:
                transition = "exit"
            elif is_inside_now and was_inside_prev:
                transition = "dwell"

            # Check if transition matches trigger configuration
            if transition:
                triggered_events.append({
                    "geofence_id": fence.id,
                    "name": fence.name,
                    "transition": transition,
                    "distance_meters": dist,
                    "trigger_type": fence.trigger_type,
                    "active_trigger": (transition == fence.trigger_type or fence.trigger_type == "dwell")
                })
        return triggered_events

    def _distance_meters(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        R = 6371000.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c


class SpatialAnalyticsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log_event(
        self,
        event_type: str,
        coordinates_dict: dict,
        zoom_level: Optional[int] = None,
        result_count: int = 0,
        response_time_ms: int = 0,
        user_id: Optional[uuid.UUID] = None
    ) -> SpatialEvent:
        event = SpatialEvent(
            id=uuid.uuid4(),
            event_type=event_type,
            coordinates_json=coordinates_dict,
            zoom_level=zoom_level,
            result_count=result_count,
            response_time_ms=response_time_ms,
            user_id=user_id
        )
        self.db.add(event)
        await self.db.commit()
        return event
