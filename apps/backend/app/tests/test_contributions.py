import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID

from app.main import app
from app.models.auth import User, Role
from app.models.registry import HeritageAsset, HeritageCategory
from app.models.contributions import Contribution, ContributionVersion, Review, Verification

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
async def test_contribution_lifecycle_and_transitions(db_session: AsyncSession):
    # pyrefly: ignore [unexpected-keyword]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Fetch tokens for Contributor, Researcher, Moderator, Admin
        contrib_token = await get_token_for_role(ac, "contrib-wf@example.com", "Contributor", db_session)
        research_token = await get_token_for_role(ac, "researcher-wf@example.com", "Researcher", db_session)
        mod_token = await get_token_for_role(ac, "mod-wf@example.com", "Moderator", db_session)
        admin_token = await get_token_for_role(ac, "admin-wf@example.com", "PlatformAdministrator", db_session)

        # 2. Retrieve category ID
        cat_query = await db_session.execute(select(HeritageCategory).where(HeritageCategory.name == "Fort"))
        cat_id = cat_query.scalars().first().id

        # 3. Create Draft Contribution (for a NEW asset creation)
        contrib_payload = {
            "title": "Red Fort Proposal",
            "description": "Proposal to add Red Fort Delhi",
            "change_summary": "Initial draft details",
            "payload": {
                "asset_code": "BHN-FRT-002",
                "title": "Delhi Red Fort",
                "slug": "delhi-red-fort",
                "summary": "Mughal era sand stone fort",
                "description": "Historically significant Mughal imperial palace complex in Delhi built in 1639.",
                "heritage_type": "tangible",
                "preservation_status": "intact",
                "category_id": str(cat_id)
            }
        }

        # Create
        res_create = await ac.post(
            "/api/v1/contributions",
            json=contrib_payload,
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_create.status_code == 201
        contrib = res_create.json()
        assert contrib["status"] == "draft"
        contrib_id = contrib["id"]

        # 4. Verify version history increments on edit
        edit_payload = {
            "title": "Red Fort Delhi Proposal v2",
            "payload": {
                **contrib_payload["payload"],
                "summary": "Mughal imperial fort in Delhi built of red sandstone"
            }
        }
        res_edit = await ac.patch(
            f"/api/v1/contributions/{contrib_id}",
            json=edit_payload,
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_edit.status_code == 200
        
        # Verify db version count
        query_ver = await db_session.execute(select(ContributionVersion).where(ContributionVersion.contribution_id == UUID(contrib_id)))
        versions = query_ver.scalars().all()
        assert len(versions) == 2
        assert versions[1].version_number == 2

        # 5. Test invalid workflow transition: Cannot publish draft directly (400/422 status)
        fail_pub = await ac.post(
            f"/api/v1/contributions/{contrib_id}/publish",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert fail_pub.status_code == 422

        # 6. Submit Draft (transition to submitted)
        res_sub = await ac.post(
            f"/api/v1/contributions/{contrib_id}/submit",
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_sub.status_code == 200
        assert res_sub.json()["status"] == "submitted"

        # 7. Researcher adds a Review (auto-transitions status to under_review)
        review_payload = {
            "decision": "approve",
            "comments": "Historical payload validated against records",
            "confidence_score": 0.95
        }
        res_rev = await ac.post(
            f"/api/v1/contributions/{contrib_id}/reviews",
            json=review_payload,
            headers={"Authorization": f"Bearer {research_token}"}
        )
        assert res_rev.status_code == 201
        
        # Verify status transitioned to under_review
        res_get = await ac.get(f"/api/v1/contributions/{contrib_id}", headers={"Authorization": f"Bearer {research_token}"})
        assert res_get.json()["status"] == "under_review"

        # 8. Researcher submits a Verification status
        ver_payload = {
            "verification_type": "historical_accuracy",
            "verification_notes": "Red sandstone structure verified dating to Shah Jahan era",
            "verification_status": "verified"
        }
        res_ver = await ac.post(
            f"/api/v1/contributions/{contrib_id}/verifications",
            json=ver_payload,
            headers={"Authorization": f"Bearer {research_token}"}
        )
        assert res_ver.status_code == 201
        assert res_ver.json()["verification_status"] == "verified"

        # 9. Moderator Approves
        res_app = await ac.post(
            f"/api/v1/contributions/{contrib_id}/approve",
            json={"reason": "Reviews and verifications look great"},
            headers={"Authorization": f"Bearer {mod_token}"}
        )
        assert res_app.status_code == 200
        assert res_app.json()["status"] == "approved"

        # 10. Admin Publishes Contribution (Applying change payload to build new HeritageAsset in DB)
        res_pub = await ac.post(
            f"/api/v1/contributions/{contrib_id}/publish",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert res_pub.status_code == 200
        assert res_pub.json()["status"] == "published"
        
        published_asset_id = res_pub.json()["heritage_asset_id"]
        assert published_asset_id is not None

        # 11. Assert HeritageAsset actually exists in registry and has correct payload values
        asset_query = await db_session.execute(select(HeritageAsset).where(HeritageAsset.id == UUID(published_asset_id)))
        asset = asset_query.scalars().first()
        assert asset is not None
        assert asset.title == "Delhi Red Fort"
        assert asset.slug == "delhi-red-fort"
        assert asset.asset_code == "BHN-FRT-002"
        assert asset.summary == "Mughal imperial fort in Delhi built of red sandstone"

@pytest.mark.asyncio
async def test_contributor_draft_access_controls(db_session: AsyncSession):
    # pyrefly: ignore [unexpected-keyword]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib1 = await get_token_for_role(ac, "c1@example.com", "Contributor", db_session)
        contrib2 = await get_token_for_role(ac, "c2@example.com", "Contributor", db_session)

        # Contributor 1 creates a draft
        payload = {
            "title": "C1 Proposal",
            "payload": {"field": "value"}
        }
        res = await ac.post("/api/v1/contributions", json=payload, headers={"Authorization": f"Bearer {contrib1}"})
        assert res.status_code == 201
        c1_id = res.json()["id"]

        # Contributor 2 tries to update Contributor 1's draft (should return 403 Forbidden)
        res_fail = await ac.patch(
            f"/api/v1/contributions/{c1_id}",
            json={"title": "C2 Edit attempt"},
            headers={"Authorization": f"Bearer {contrib2}"}
        )
        assert res_fail.status_code == 403

