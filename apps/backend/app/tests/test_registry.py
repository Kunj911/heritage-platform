import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID

from app.main import app
from app.models.auth import User, Role
from app.models.registry import HeritageAsset, Location, HistoricalPeriod, HeritageCategory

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
async def test_registry_taxonomy_listing(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "visitor-tax@example.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        # 1. Fetch categories
        cat_res = await ac.get("/api/v1/categories", headers=headers)
        assert cat_res.status_code == 200
        cats = cat_res.json()
        assert len(cats) >= 6
        assert any(c["name"] == "Temple" for c in cats)

        # 2. Fetch periods
        period_res = await ac.get("/api/v1/historical-periods", headers=headers)
        assert period_res.status_code == 200
        periods = period_res.json()
        assert len(periods) >= 4
        assert any(p["name"] == "Ancient" for p in periods)

@pytest.mark.asyncio
async def test_locations_crud(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "contrib-loc@example.com", "Contributor", db_session)
        headers = {"Authorization": f"Bearer {contrib_token}"}

        # Create Location
        payload = {
            "latitude": 12.9716,
            "longitude": 77.5946,
            "address": "MG Road",
            "city": "Bengaluru",
            "state": "Karnataka",
            "country": "India"
        }
        res = await ac.post("/api/v1/locations", json=payload, headers=headers)
        assert res.status_code == 201
        loc = res.json()
        assert loc["city"] == "Bengaluru"
        assert "id" in loc
        
        loc_uuid = loc["id"]

        # Read Location
        visitor_token = await get_token_for_role(ac, "visitor-loc@example.com", "Visitor", db_session)
        read_res = await ac.get(f"/api/v1/locations/{loc_uuid}", headers={"Authorization": f"Bearer {visitor_token}"})
        assert read_res.status_code == 200
        assert read_res.json()["address"] == "MG Road"

@pytest.mark.asyncio
async def test_heritage_asset_lifecycle_and_permissions(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        visitor_token = await get_token_for_role(ac, "visitor-lifecycle@example.com", "Visitor", db_session)
        contrib_token = await get_token_for_role(ac, "contrib-lifecycle@example.com", "Contributor", db_session)
        mod_token = await get_token_for_role(ac, "mod-lifecycle@example.com", "Moderator", db_session)
        admin_token = await get_token_for_role(ac, "admin-lifecycle@example.com", "PlatformAdministrator", db_session)

        # 1. Fetch category and period ID
        cat_query = await db_session.execute(select(HeritageCategory).where(HeritageCategory.name == "Temple"))
        cat_id = cat_query.scalars().first().id

        period_query = await db_session.execute(select(HistoricalPeriod).where(HistoricalPeriod.name == "Medieval"))
        period_id = period_query.scalars().first().id

        # 2. Test create permission: Visitor should be unauthorized (403)
        asset_payload = {
            "asset_code": "BHN-TMP-001",
            "title": "Hampi Shore Temple",
            "slug": "hampi-shore-temple",
            "summary": "Medieval stone temple ruins",
            "description": "Exquisite medieval carving and structural wonders in Hampi.",
            "heritage_type": "tangible",
            "preservation_status": "intact",
            "category_id": str(cat_id),
            "historical_period_id": str(period_id)
        }
        
        fail_res = await ac.post("/api/v1/heritage-assets", json=asset_payload, headers={"Authorization": f"Bearer {visitor_token}"})
        assert fail_res.status_code == 403

        # 3. Create successfully as Contributor
        create_res = await ac.post("/api/v1/heritage-assets", json=asset_payload, headers={"Authorization": f"Bearer {contrib_token}"})
        assert create_res.status_code == 201
        asset = create_res.json()
        assert asset["title"] == "Hampi Shore Temple"
        assert asset["verification_status"] == "pending"
        
        asset_id = asset["id"]

        # 4. Duplicate slug or code raises validation error (422/400)
        dup_res = await ac.post("/api/v1/heritage-assets", json=asset_payload, headers={"Authorization": f"Bearer {contrib_token}"})
        assert dup_res.status_code == 422

        # 5. Update permission: Contributor should be forbidden (403)
        update_payload = {"title": "Hampi Royal Temple"}
        fail_update = await ac.patch(f"/api/v1/heritage-assets/{asset_id}", json=update_payload, headers={"Authorization": f"Bearer {contrib_token}"})
        assert fail_update.status_code == 403

        # 6. Update successfully as Moderator
        update_ok = await ac.patch(f"/api/v1/heritage-assets/{asset_id}", json=update_payload, headers={"Authorization": f"Bearer {mod_token}"})
        assert update_ok.status_code == 200
        assert update_ok.json()["title"] == "Hampi Royal Temple"

        # 7. Delete permission: Moderator should be forbidden (403)
        fail_del = await ac.delete(f"/api/v1/heritage-assets/{asset_id}", headers={"Authorization": f"Bearer {mod_token}"})
        assert fail_del.status_code == 403

        # 8. Delete successfully as Admin (returns 204)
        del_ok = await ac.delete(f"/api/v1/heritage-assets/{asset_id}", headers={"Authorization": f"Bearer {admin_token}"})
        assert del_ok.status_code == 204

        # 9. Verify get deleted asset returns 404
        gone_res = await ac.get(f"/api/v1/heritage-assets/{asset_id}", headers={"Authorization": f"Bearer {visitor_token}"})
        assert gone_res.status_code == 404

@pytest.mark.asyncio
async def test_intangible_asset_creation(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "contrib-intangible@example.com", "Contributor", db_session)
        headers = {"Authorization": f"Bearer {contrib_token}"}

        # Fetch category and period ID
        cat_query = await db_session.execute(select(HeritageCategory).where(HeritageCategory.name == "Oral Tradition"))
        cat_id = cat_query.scalars().first().id

        intangible_payload = {
            "asset_code": "BHN-INT-002",
            "title": "Sanskrit Vedic Chanting",
            "slug": "sanskrit-vedic-chanting",
            "summary": "Ancient tradition of chanting",
            "heritage_type": "intangible",
            "category_id": str(cat_id),
            "intangible_details": {
                "practice_frequency": "daily",
                "associated_community": "Vedic Scholars",
                "threat_level": "low",
                "documentation_status": "fully_documented"
            }
        }

        # Create intangible asset
        res = await ac.post("/api/v1/heritage-assets", json=intangible_payload, headers=headers)
        assert res.status_code == 201
        data = res.json()
        assert data["heritage_type"] == "intangible"
        assert data["intangible_details"]["practice_frequency"] == "daily"
        assert data["intangible_details"]["associated_community"] == "Vedic Scholars"
