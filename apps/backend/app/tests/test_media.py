import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID, uuid4

from app.main import app
from app.models.auth import User, Role
from app.models.media import MediaAsset, MediaMetadata, MediaRelationship, MediaProcessingJob
from app.models.registry import HeritageAsset, HeritageCategory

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
async def test_media_lifecycle_and_processing(db_session: AsyncSession):
    # pyrefly: ignore [unexpected-keyword]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Fetch tokens for Contributor, Moderator, Admin
        contrib_token = await get_token_for_role(ac, "contrib-med@example.com", "Contributor", db_session)
        admin_token = await get_token_for_role(ac, "admin-med@example.com", "PlatformAdministrator", db_session)

        # 2. Request upload URL (Valid image asset creation)
        payload = {
            "title": "Historical Fort Photo",
            "description": "Red fort south gate entrance view",
            "media_type": "image",
            "mime_type": "image/jpeg",
            "file_size": 1500000,
            "filename": "fort_south.jpg"
        }
        
        res = await ac.post(
            "/api/v1/media/upload-url",
            json=payload,
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res.status_code == 201
        res_data = res.json()
        assert "upload_url" in res_data
        media_id = res_data["media_id"]
        assert media_id is not None
        
        # Verify initial asset status is pending_upload
        res_get = await ac.get(
            f"/api/v1/media/{media_id}",
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_get.status_code == 200
        assert res_get.json()["status"] == "pending_upload"

        # 3. Simulate Complete Upload (Client finished PUTting file to R2)
        res_complete = await ac.post(
            f"/api/v1/media/{media_id}/upload-complete",
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_complete.status_code == 200
        assert res_complete.json()["status"] == "uploaded"

        # 4. Background processing was spawned. Let's run it synchronously for validation
        query = await db_session.execute(select(MediaAsset).where(MediaAsset.id == UUID(media_id)))
        asset = query.scalars().first()
        assert asset is not None
        
        from app.services.media import MediaProcessingService
        processor = MediaProcessingService(db_session)
        processed_asset = await processor.process_media(asset)
        assert processed_asset.status == "approved"

        # Verify metadata record created
        meta_query = await db_session.execute(select(MediaMetadata).where(MediaMetadata.media_asset_id == UUID(media_id)))
        meta = meta_query.scalars().first()
        assert meta is not None
        assert meta.metadata_json.get("width", 0) >= 0

        # Verify processing jobs created
        job_query = await db_session.execute(select(MediaProcessingJob).where(MediaProcessingJob.media_asset_id == UUID(media_id)))
        jobs = job_query.scalars().all()
        assert len(jobs) == 2  # virus_scan & metadata_extraction

        # 5. Retrieve Download URL for approved media
        res_dl = await ac.get(
            f"/api/v1/media/{media_id}/download-url",
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_dl.status_code == 200
        assert "download_url" in res_dl.json()

        # 6. Link Media polymorphically
        cat_query = await db_session.execute(select(HeritageCategory).where(HeritageCategory.name == "Fort"))
        cat_id = cat_query.scalars().first().id

        # Create asset to link to
        linked_asset_id = uuid4()
        link_asset = HeritageAsset(
            id=linked_asset_id,
            asset_code="MED-LNK-001",
            title="Linked Asset Fort",
            slug="linked-asset-fort",
            category_id=cat_id
        )
        db_session.add(link_asset)
        await db_session.commit()

        link_payload = {
            "linked_type": "heritage_asset",
            "linked_id": str(linked_asset_id)
        }
        res_link = await ac.post(
            f"/api/v1/media/{media_id}/link",
            json=link_payload,
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_link.status_code == 201
        
        # Verify relationship exists
        rel_query = await db_session.execute(
            select(MediaRelationship).where(
                and_(
                    MediaRelationship.media_asset_id == UUID(media_id),
                    MediaRelationship.linked_type == "heritage_asset",
                    MediaRelationship.linked_id == linked_asset_id
                )
            )
        )
        assert rel_query.scalars().first() is not None

        # Unlink
        res_unlink = await ac.request(
            "DELETE",
            f"/api/v1/media/{media_id}/link",
            json=link_payload,
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_unlink.status_code == 200

        # 7. Delete media asset (Contributor role should not be allowed to delete, must be admin)
        res_del_fail = await ac.delete(
            f"/api/v1/media/{media_id}",
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_del_fail.status_code == 403

        # Admin deletes media
        res_del_ok = await ac.delete(
            f"/api/v1/media/{media_id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert res_del_ok.status_code == 204

        # Verify media is soft deleted (not returned by get)
        res_get_deleted = await ac.get(
            f"/api/v1/media/{media_id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert res_get_deleted.status_code == 404

@pytest.mark.asyncio
async def test_media_validations(db_session: AsyncSession):
    # pyrefly: ignore [unexpected-keyword]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "validation@example.com", "Contributor", db_session)

        # Size limit error (Oversized image)
        res_size = await ac.post(
            "/api/v1/media/upload-url",
            json={
                "title": "Giant Image",
                "description": "desc",
                "media_type": "image",
                "mime_type": "image/jpeg",
                "file_size": 25 * 1024 * 1024,  # 25 MB (Limit is 10 MB)
                "filename": "giant.jpg"
            },
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_size.status_code == 422
        assert "size" in str(res_size.json()).lower()

        # Double extension attack block
        res_attack = await ac.post(
            "/api/v1/media/upload-url",
            json={
                "title": "Trojan",
                "description": "desc",
                "media_type": "image",
                "mime_type": "image/jpeg",
                "file_size": 50000,
                "filename": "malicious.exe.jpg"
            },
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_attack.status_code == 422
        assert "double-extension" in str(res_attack.json()).lower()

        # Executable file extension block
        res_exe = await ac.post(
            "/api/v1/media/upload-url",
            json={
                "title": "Trojan 2",
                "description": "desc",
                "media_type": "document",
                "mime_type": "application/octet-stream",
                "file_size": 5000,
                "filename": "malicious.exe"
            },
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res_exe.status_code == 422

@pytest.mark.asyncio
async def test_infected_media_flagged(db_session: AsyncSession):
    # pyrefly: ignore [unexpected-keyword]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "infected@example.com", "Contributor", db_session)
        
        # Create media with title containing "infected"
        res = await ac.post(
            "/api/v1/media/upload-url",
            json={
                "title": "Infected File Example",
                "description": "desc",
                "media_type": "image",
                "mime_type": "image/png",
                "file_size": 200000,
                "filename": "eicar_file.png"
            },
            headers={"Authorization": f"Bearer {contrib_token}"}
        )
        assert res.status_code == 201
        media_id = res.json()["media_id"]

        # Complete upload
        await ac.post(
            f"/api/v1/media/{media_id}/upload-complete",
            headers={"Authorization": f"Bearer {contrib_token}"}
        )

        # Run pipeline
        query = await db_session.execute(select(MediaAsset).where(MediaAsset.id == UUID(media_id)))
        asset = query.scalars().first()
        
        from app.services.media import MediaProcessingService
        processor = MediaProcessingService(db_session)
        processed_asset = await processor.process_media(asset)
        
        assert processed_asset.status == "rejected"
