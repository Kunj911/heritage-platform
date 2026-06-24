import pytest
import uuid
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID
from datetime import datetime, timezone

from app.main import app
from app.models.auth import User, Role
from app.models.registry import HeritageAsset, Location, HistoricalPeriod, HeritageCategory
from app.models.gis import ProtectedZone, Geofence, LocationCluster, SpatialEvent
from app.services.gis_worker import rebuild_clusters_background

# Helper to register and login users with specific roles
async def get_token_for_role(ac: AsyncClient, email: str, role_name: str, db: AsyncSession) -> str:
    await ac.post("/api/v1/auth/register", json={
        "email": email,
        "password": "SecurePassword123!",
        "first_name": "User",
        "last_name": role_name
    })
    
    query = await db.execute(select(User).where(User.email == email))
    user = query.scalars().first()
    user.email_verified = True
    user.roles = []
    
    role_query = await db.execute(select(Role).where(Role.name == role_name))
    target_role = role_query.scalars().first()
    if target_role:
        user.roles.append(target_role)
    await db.commit()
    
    await ac.post("/api/v1/auth/login", json={
        "email": email,
        "password": "SecurePassword123!"
    })
    return str(ac.cookies.get("access_token", ""))

@pytest.mark.asyncio
async def test_radius_and_bounding_box_search(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        visitor_token = await get_token_for_role(ac, "visitor-gis1@example.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {visitor_token}"}

        # Seed Locations
        loc_delhi = Location(
            id=uuid.uuid4(),
            latitude=28.6139,
            longitude=77.2090,
            address="New Delhi Center",
            country="India"
        )
        loc_jaipur = Location(
            id=uuid.uuid4(),
            latitude=26.9124,
            longitude=75.7873,
            address="Jaipur Center",
            country="India"
        )
        db_session.add_all([loc_delhi, loc_jaipur])
        await db_session.flush()

        # Seed Heritage Assets
        asset_delhi = HeritageAsset(
            id=uuid.uuid4(),
            asset_code="BHN-GIS-001",
            title="Delhi Monument",
            slug="delhi-monument",
            heritage_type="tangible",
            preservation_status="intact",
            visibility_level="public",
            verification_status="verified",
            location_id=loc_delhi.id
        )
        asset_jaipur = HeritageAsset(
            id=uuid.uuid4(),
            asset_code="BHN-GIS-002",
            title="Jaipur Palace",
            slug="jaipur-palace",
            heritage_type="tangible",
            preservation_status="intact",
            visibility_level="public",
            verification_status="verified",
            location_id=loc_jaipur.id
        )
        db_session.add_all([asset_delhi, asset_jaipur])
        await db_session.commit()

        # 1. Radius search centered at Delhi (radius = 50km)
        radius_res = await ac.post(
            "/api/v1/maps/radius-search",
            json={
                "latitude": 28.6,
                "longitude": 77.2,
                "radius_meters": 50000.0
            },
            headers=headers
        )
        assert radius_res.status_code == 200
        data_radius = radius_res.json()
        assert len(data_radius) == 1
        assert data_radius[0]["asset"]["title"] == "Delhi Monument"
        assert data_radius[0]["distance_meters"] > 0

        # 2. Bounding box search covering both Delhi and Jaipur
        bbox_res = await ac.post(
            "/api/v1/maps/bounding-box",
            json={
                "north": 30.0,
                "south": 25.0,
                "east": 78.0,
                "west": 75.0
            },
            headers=headers
        )
        assert bbox_res.status_code == 200
        data_bbox = bbox_res.json()
        assert len(data_bbox) == 2
        titles = [item["asset"]["title"] for item in data_bbox]
        assert "Delhi Monument" in titles
        assert "Jaipur Palace" in titles


@pytest.mark.asyncio
async def test_protected_zones_crud_and_containment(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        visitor_token = await get_token_for_role(ac, "visitor-zone@example.com", "Visitor", db_session)
        mod_token = await get_token_for_role(ac, "mod-zone@example.com", "Moderator", db_session)

        # WKT coordinate polygon for Delhi central area
        delhi_wkt = "POLYGON((77.15 28.55, 77.25 28.55, 77.25 28.65, 77.15 28.65, 77.15 28.55))"

        # 1. Visitor attempts to create protected zone -> Forbidden (403)
        res_fail = await ac.post(
            "/api/v1/protected-zones",
            json={
                "name": "Delhi Heritage Sanctuary",
                "zone_type": "protected",
                "wkt_geometry": delhi_wkt,
                "description": "Archaeological zone in Delhi",
                "status": "active"
            },
            headers={"Authorization": f"Bearer {visitor_token}"}
        )
        assert res_fail.status_code == 403

        # 2. Moderator creates protected zone successfully (201)
        res_ok = await ac.post(
            "/api/v1/protected-zones",
            json={
                "name": "Delhi Heritage Sanctuary",
                "zone_type": "protected",
                "wkt_geometry": delhi_wkt,
                "description": "Archaeological zone in Delhi",
                "status": "active"
            },
            headers={"Authorization": f"Bearer {mod_token}"}
        )
        assert res_ok.status_code == 201
        zone_data = res_ok.json()
        assert zone_data["name"] == "Delhi Heritage Sanctuary"
        zone_id = zone_data["id"]

        # 3. Retrieve zones list
        res_list = await ac.get("/api/v1/protected-zones")
        assert res_list.status_code == 200
        assert len(res_list.json()) >= 1

        # 4. Containment check via database query or ray-casting fallback (ST_Contains simulation)
        # Coordinate inside Delhi box (28.61, 77.20)
        from app.services.gis import ProtectedZoneService
        service = ProtectedZoneService(db_session)
        inside_zones = await service.check_containment(28.61, 77.20)
        assert len(inside_zones) == 1
        assert inside_zones[0].name == "Delhi Heritage Sanctuary"

        # Coordinate outside Delhi box (28.9, 77.9)
        outside_zones = await service.check_containment(28.9, 77.9)
        assert len(outside_zones) == 0


@pytest.mark.asyncio
async def test_geofencing_triggers(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        admin_token = await get_token_for_role(ac, "admin-fence@example.com", "PlatformAdministrator", db_session)
        headers = {"Authorization": f"Bearer {admin_token}"}

        # Seed a Location and Asset first since the db is completely fresh for this test function
        loc = Location(
            id=uuid.uuid4(),
            latitude=28.6139,
            longitude=77.2090,
            address="Delhi Site Location",
            country="India"
        )
        db_session.add(loc)
        await db_session.flush()

        asset = HeritageAsset(
            id=uuid.uuid4(),
            asset_code="BHN-GIS-003",
            title="Delhi Site",
            slug="delhi-site",
            heritage_type="tangible",
            preservation_status="intact",
            visibility_level="public",
            verification_status="verified",
            location_id=loc.id
        )
        db_session.add(asset)
        await db_session.commit()

        # Query a seed asset
        asset_q = await db_session.execute(select(HeritageAsset).limit(1))
        asset = asset_q.scalars().first()
        assert asset is not None

        # 1. Create a geofence around the asset (centered at 28.6139, 77.2090)
        fence_payload = {
            "name": "Delhi Site Perimeter",
            "heritage_asset_id": str(asset.id),
            "latitude": 28.6139,
            "longitude": 77.2090,
            "radius_meters": 100.0,
            "trigger_type": "enter"
        }
        res_fence = await ac.post("/api/v1/geofences", json=fence_payload, headers=headers)
        assert res_fence.status_code == 201
        fence = res_fence.json()
        fence_id = fence["id"]

        # 2. Check position inside -> Should trigger "enter"
        check_payload = {
            "latitude": 28.6140, # very close to center
            "longitude": 77.2091,
            "previous_inside_fences": []
        }
        res_check1 = await ac.post("/api/v1/geofences/check", json=check_payload, headers=headers)
        assert res_check1.status_code == 200
        triggers1 = res_check1.json()
        assert len(triggers1) == 1
        assert triggers1[0]["geofence_id"] == fence_id
        assert triggers1[0]["transition"] == "enter"
        assert triggers1[0]["active_trigger"] is True

        # 3. Check position moving outside while previously inside -> Should trigger "exit"
        check_payload_out = {
            "latitude": 28.9000, # far away
            "longitude": 77.9000,
            "previous_inside_fences": [fence_id]
        }
        res_check2 = await ac.post("/api/v1/geofences/check", json=check_payload_out, headers=headers)
        assert res_check2.status_code == 200
        triggers2 = res_check2.json()
        assert len(triggers2) == 1
        assert triggers2[0]["transition"] == "exit"


@pytest.mark.asyncio
async def test_clustering_engine_rebuild(db_session: AsyncSession):
    # Seed a Location and Asset first since the db is completely fresh for this test function
    loc = Location(
        id=uuid.uuid4(),
        latitude=28.6139,
        longitude=77.2090,
        address="Delhi Clustering Location",
        country="India"
    )
    db_session.add(loc)
    await db_session.flush()

    asset = HeritageAsset(
        id=uuid.uuid4(),
        asset_code="BHN-GIS-004",
        title="Delhi Clustering Site",
        slug="delhi-clustering-site",
        heritage_type="tangible",
        preservation_status="intact",
        visibility_level="public",
        verification_status="verified",
        location_id=loc.id
    )
    db_session.add(asset)
    await db_session.commit()

    # Execute the background cluster rebuilding job
    await rebuild_clusters_background(db_session)
    
    # Query database and verify that clusters are successfully precomputed
    stmt = select(LocationCluster)
    res = await db_session.execute(stmt)
    clusters = res.scalars().all()
    assert len(clusters) > 0
    assert clusters[0].zoom_level in range(1, 16)
    assert "ids" in clusters[0].asset_ids


@pytest.mark.asyncio
async def test_map_layers_seeding(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.get("/api/v1/maps/layers")
        assert res.status_code == 200
        layers = res.json()
        # Verify default layers were automatically seeded
        assert len(layers) == 5
        types = [l["layer_type"] for l in layers]
        assert "assets" in types
        assert "zones" in types
