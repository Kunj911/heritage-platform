import pytest
import uuid
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID
from datetime import datetime, timezone

from app.main import app
from app.models.auth import User, Role
from app.models.registry import HeritageAsset, Location, HistoricalPeriod, HeritageCategory, HeritageTag
from app.models.search import SearchQuery, SearchClick, SearchSuggestion, SearchSyncJob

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
async def test_full_text_search_and_rbac_filtering(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Get tokens
        visitor_token = await get_token_for_role(ac, "visitor-search@example.com", "Visitor", db_session)
        contrib_token = await get_token_for_role(ac, "contrib-search@example.com", "Contributor", db_session)
        admin_token = await get_token_for_role(ac, "admin-search@example.com", "PlatformAdministrator", db_session)
        
        # Get Category and Period
        cat_query = await db_session.execute(select(HeritageCategory).where(HeritageCategory.name == "Temple"))
        cat = cat_query.scalars().first()
        
        period_query = await db_session.execute(select(HistoricalPeriod).where(HistoricalPeriod.name == "Medieval"))
        period = period_query.scalars().first()

        # Seed tags
        tag_history_q = await db_session.execute(select(HeritageTag).where(HeritageTag.name == "History"))
        tag_history = tag_history_q.scalars().first()
        if not tag_history:
            tag_history = HeritageTag(id=uuid.uuid4(), name="History", slug="history")
            db_session.add(tag_history)
        tag_stone = HeritageTag(id=uuid.uuid4(), name="Stone", slug="stone")
        db_session.add(tag_stone)
        await db_session.commit()

        # Create assets with different visibilities and creators
        # Asset 1: public and verified
        asset1 = HeritageAsset(
            id=uuid.uuid4(),
            asset_code="BHN-TMP-991",
            title="Golden Temple of Amritsar",
            slug="golden-temple-amritsar",
            summary="A magnificent temple covered in gold",
            description="Historically unique and sacred Sikh shrine located in Amritsar.",
            heritage_type="tangible",
            preservation_status="intact",
            visibility_level="public",
            verification_status="verified",
            category_id=cat.id,
            historical_period_id=period.id,
            created_by="contrib-search@example.com"
        )
        asset1.tags.append(tag_history)

        # Asset 2: restricted, verified (owned by contrib-search)
        asset2 = HeritageAsset(
            id=uuid.uuid4(),
            asset_code="BHN-TMP-992",
            title="Secret Ancient Shrine",
            slug="secret-ancient-shrine",
            summary="Secret temple in the valley",
            description="Mysterious stone structures hidden in a deep valley.",
            heritage_type="tangible",
            preservation_status="endangered",
            visibility_level="restricted",
            verification_status="verified",
            category_id=cat.id,
            historical_period_id=period.id,
            created_by="contrib-search@example.com"
        )
        asset2.tags.append(tag_stone)

        # Asset 3: public, pending verification
        asset3 = HeritageAsset(
            id=uuid.uuid4(),
            asset_code="BHN-TMP-993",
            title="Pending Palace Fort",
            slug="pending-palace-fort",
            summary="Unverified fort description",
            description="Historic fort awaiting review.",
            heritage_type="tangible",
            preservation_status="damaged",
            visibility_level="public",
            verification_status="pending",
            category_id=cat.id,
            historical_period_id=period.id,
            created_by="other-contrib@example.com"
        )

        db_session.add_all([asset1, asset2, asset3])
        await db_session.commit()

        # 1. Search as Anonymous Guest (or Visitor token) - should only see verified public (Asset 1)
        res_visitor = await ac.post(
            "/api/v1/search",
            json={"query_text": "Temple"},
            headers={"Authorization": f"Bearer {visitor_token}"}
        )
        assert res_visitor.status_code == 200
        data_visitor = res_visitor.json()
        assert data_visitor["total"] == 1
        assert data_visitor["results"][0]["title"] == "Golden Temple of Amritsar"
        assert "query_id" in data_visitor

        # 2. Search as Contributor who owns Asset 2 - should see both Asset 1 and Asset 2
        res_contrib = await ac.post(
            "/api/v1/search",
            json={"query_text": "shrine"},
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_contrib.status_code == 200
        data_contrib = res_contrib.json()
        # "shrine" appears in Golden Temple ("shrine") and Secret Ancient Shrine ("Shrine")
        # Let's verify that Secret Ancient Shrine is present
        titles = [r["title"] for r in data_contrib["results"]]
        assert "Secret Ancient Shrine" in titles

        # 3. Search as Contributor with a query that matches Asset 3 (Pending Palace Fort)
        # Should NOT see Asset 3 since it is pending verification and visitor/contrib cannot see unverified.
        res_contrib_pending = await ac.post(
            "/api/v1/search",
            json={"query_text": "Palace"},
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_contrib_pending.status_code == 200
        assert res_contrib_pending.json()["total"] == 0

        # 4. Search as Admin - should see Asset 3 since they see all (verified and pending)
        res_admin = await ac.post(
            "/api/v1/search",
            json={"query_text": "Palace"},
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert res_admin.status_code == 200
        assert res_admin.json()["total"] == 1
        assert res_admin.json()["results"][0]["title"] == "Pending Palace Fort"


@pytest.mark.asyncio
async def test_search_facets_and_filtering(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        visitor_token = await get_token_for_role(ac, "visitor-facets@example.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {visitor_token}"}

        # Query with facet checking
        res = await ac.post(
            "/api/v1/search",
            json={"query_text": "Temple"},
            headers=headers
        )
        assert res.status_code == 200
        facets = res.json()["facets"]
        assert "heritage_type" in facets
        assert "preservation_status" in facets
        assert "category" in facets
        assert "tags" in facets

        # Query filtering by tags
        res_tag_filter = await ac.post(
            "/api/v1/search",
            json={"tags": ["History"]},
            headers=headers
        )
        assert res_tag_filter.status_code == 200
        assert res_tag_filter.json()["total"] >= 1
        assert res_tag_filter.json()["results"][0]["title"] == "Golden Temple of Amritsar"


@pytest.mark.asyncio
async def test_geo_queries_and_sorting(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        visitor_token = await get_token_for_role(ac, "visitor-geo@example.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {visitor_token}"}

        # 1. Seed Locations
        # Delhi Location
        loc_delhi = Location(
            id=uuid.uuid4(),
            latitude=28.6139,
            longitude=77.2090,
            address="New Delhi Center",
            country="India"
        )
        # Jaipur Location (~240 km away from Delhi)
        loc_jaipur = Location(
            id=uuid.uuid4(),
            latitude=26.9124,
            longitude=75.7873,
            address="Jaipur Center",
            country="India"
        )
        db_session.add_all([loc_delhi, loc_jaipur])
        await db_session.flush()

        # 2. Seed Heritage Assets linked to locations
        asset_delhi = HeritageAsset(
            id=uuid.uuid4(),
            asset_code="BHN-LOC-001",
            title="Delhi Red Monument",
            slug="delhi-red-monument",
            summary="Monument in Delhi",
            heritage_type="tangible",
            preservation_status="intact",
            visibility_level="public",
            verification_status="verified",
            location_id=loc_delhi.id
        )
        asset_jaipur = HeritageAsset(
            id=uuid.uuid4(),
            asset_code="BHN-LOC-002",
            title="Jaipur Palace Monument",
            slug="jaipur-palace-monument",
            summary="Palace in Jaipur",
            heritage_type="tangible",
            preservation_status="intact",
            visibility_level="public",
            verification_status="verified",
            location_id=loc_jaipur.id
        )
        db_session.add_all([asset_delhi, asset_jaipur])
        await db_session.commit()

        # 3. Test Radius Search centered at Delhi (radius = 50km)
        res_radius_close = await ac.post(
            "/api/v1/search/geo",
            json={
                "latitude": 28.6,
                "longitude": 77.2,
                "radius_km": 50.0
            },
            headers=headers
        )
        assert res_radius_close.status_code == 200
        data_radius = res_radius_close.json()
        assert data_radius["total"] == 1
        assert data_radius["results"][0]["title"] == "Delhi Red Monument"

        # 4. Test Bounding Box Search covering both Delhi and Jaipur
        # Min Lat = 25.0, Max Lat = 30.0, Min Lon = 75.0, Max Lon = 78.0
        res_bbox = await ac.post(
            "/api/v1/search/geo",
            json={
                "min_latitude": 25.0,
                "max_latitude": 30.0,
                "min_longitude": 75.0,
                "max_longitude": 78.0
            },
            headers=headers
        )
        assert res_bbox.status_code == 200
        data_bbox = res_bbox.json()
        assert data_bbox["total"] == 2
        titles = [r["title"] for r in data_bbox["results"]]
        assert "Delhi Red Monument" in titles
        assert "Jaipur Palace Monument" in titles


@pytest.mark.asyncio
async def test_autocomplete_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Seed suggestions
        s1 = SearchSuggestion(id=uuid.uuid4(), phrase="Golden Temple", popularity=10)
        s2 = SearchSuggestion(id=uuid.uuid4(), phrase="Gond Art Paintings", popularity=5)
        s3 = SearchSuggestion(id=uuid.uuid4(), phrase="Taj Mahal", popularity=1)
        db_session.add_all([s1, s2, s3])
        await db_session.commit()

        # Fetch suggestions matching prefix "go"
        res = await ac.get("/api/v1/search/autocomplete?q=go")
        assert res.status_code == 200
        data = res.json()
        assert len(data["suggestions"]) == 2
        assert data["suggestions"][0] == "Golden Temple"  # highest popularity first
        assert data["suggestions"][1] == "Gond Art Paintings"


@pytest.mark.asyncio
async def test_related_content_retrieval(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        visitor_token = await get_token_for_role(ac, "visitor-related@example.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {visitor_token}"}

        # Retrieve Golden Temple and Jaipur Palace
        q1 = await db_session.execute(select(HeritageAsset).where(HeritageAsset.slug == "golden-temple-amritsar"))
        source_asset = q1.scalars().first()

        q2 = await db_session.execute(select(HeritageAsset).where(HeritageAsset.slug == "delhi-red-monument"))
        other_asset = q2.scalars().first()

        # Link both assets to the same category to establish relatedness
        source_asset.category_id = other_asset.category_id
        await db_session.commit()

        res = await ac.get(f"/api/v1/search/related/{source_asset.id}", headers=headers)
        assert res.status_code == 200
        data = res.json()
        assert len(data) >= 1
        assert data[0]["title"] == "Delhi Red Monument"


@pytest.mark.asyncio
async def test_click_analytics_logging(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        visitor_token = await get_token_for_role(ac, "visitor-click@example.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {visitor_token}"}

        # Perform a search to get a query_id
        res_search = await ac.post(
            "/api/v1/search",
            json={"query_text": "Temple"},
            headers=headers
        )
        data_search = res_search.json()
        query_id = UUID(data_search["query_id"])
        clicked_id = UUID(data_search["results"][0]["id"])

        # Post click
        click_payload = {
            "query_id": str(query_id),
            "clicked_id": str(clicked_id),
            "clicked_type": "heritage_asset",
            "position": 1
        }
        res_click = await ac.post("/api/v1/search/click", json=click_payload, headers=headers)
        assert res_click.status_code == 200
        assert res_click.json()["status"] == "success"

        # Verify db log
        click_query = await db_session.execute(select(SearchClick).where(SearchClick.search_query_id == query_id))
        click_rec = click_query.scalars().first()
        assert click_rec is not None
        assert click_rec.clicked_id == clicked_id
        assert click_rec.clicked_type == "heritage_asset"
        assert click_rec.position == 1


@pytest.mark.asyncio
async def test_admin_reindex_trigger(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        visitor_token = await get_token_for_role(ac, "visitor-reindex@example.com", "Visitor", db_session)
        admin_token = await get_token_for_role(ac, "admin-reindex@example.com", "PlatformAdministrator", db_session)

        # Non-admin trigger should be forbidden (403)
        res_fail = await ac.post(
            "/api/v1/search/reindex",
            headers={"Authorization": f"Bearer {visitor_token}"}
        )
        assert res_fail.status_code == 403

        # Admin trigger should succeed (202)
        res_ok = await ac.post(
            "/api/v1/search/reindex",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert res_ok.status_code == 202
        data = res_ok.json()
        assert data["status"] == "reindex_triggered"
        assert "job_id" in data

        # Check job in database
        job_id = UUID(data["job_id"])
        job_query = await db_session.execute(select(SearchSyncJob).where(SearchSyncJob.id == job_id))
        job = job_query.scalars().first()
        assert job is not None
        assert job.status in ["running", "completed"]
