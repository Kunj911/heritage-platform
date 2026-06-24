import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID

from app.main import app
from app.models.auth import User, Role
from app.models.family import Family, FamilyRecipe, FamilyMigration, FamilyMember
from app.models.family_tree import Person, Relationship, Gender, ParentRelationshipType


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
async def test_family_crud_lifecycle(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        admin_token = await get_token_for_role(ac, "family-crud@test.com", "PlatformAdministrator", db_session)
        headers = {"Authorization": f"Bearer {admin_token}"}

        # Create family
        res = await ac.post("/api/v1/families", json={
            "name": "Test Family",
            "origin_culture": "Indian",
            "description": "A test family"
        }, headers=headers)
        assert res.status_code == 201
        family = res.json()
        family_id = family["id"]
        assert family["name"] == "Test Family"

        # List families
        res = await ac.get("/api/v1/families", headers=headers)
        assert res.status_code == 200
        ids = [f["id"] for f in res.json()]
        assert family_id in ids

        # Get family by id
        res = await ac.get(f"/api/v1/families/{family_id}", headers=headers)
        assert res.status_code == 200
        assert res.json()["name"] == "Test Family"

        # Update family
        res = await ac.patch(f"/api/v1/families/{family_id}", json={
            "name": "Updated Family"
        }, headers=headers)
        assert res.status_code == 200
        assert res.json()["name"] == "Updated Family"

        # Delete family
        res = await ac.delete(f"/api/v1/families/{family_id}", headers=headers)
        assert res.status_code == 204


@pytest.mark.asyncio
async def test_recipe_crud_lifecycle(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "recipe-crud-c@test.com", "Contributor", db_session)
        mod_token = await get_token_for_role(ac, "recipe-crud-m@test.com", "Moderator", db_session)
        headers = {"Authorization": f"Bearer {contrib_token}"}
        mod_headers = {"Authorization": f"Bearer {mod_token}"}

        # Create family first
        res = await ac.post("/api/v1/families", json={
            "name": "Recipe Family"
        }, headers=headers)
        family_id = res.json()["id"]

        # Create recipe via nested endpoint
        res = await ac.post(f"/api/v1/families/{family_id}/recipes", json={
            "family_id": family_id,
            "title": "Grandma's Curry",
            "description": "A family favorite",
            "ingredients": {"main": "chicken", "spices": "turmeric"},
            "instructions": "Cook slowly",
            "cooking_time": 45,
            "serving_size": 4,
            "origin_region": "South India",
            "visibility": "family_only",
            "generation_source": "Grandma",
            "is_featured": True
        }, headers=headers)
        assert res.status_code == 201
        recipe = res.json()
        recipe_id = recipe["id"]
        assert recipe["title"] == "Grandma's Curry"
        assert recipe["cooking_time"] == 45
        assert recipe["is_featured"] is True

        # List recipes under family
        res = await ac.get(f"/api/v1/families/{family_id}/recipes", headers=headers)
        assert res.status_code == 200
        assert len(res.json()) == 1

        # List all recipes
        res = await ac.get("/api/v1/recipes", headers=headers)
        assert res.status_code == 200
        assert len(res.json()) == 1

        # Get recipe by id (top-level)
        res = await ac.get(f"/api/v1/recipes/{recipe_id}", headers=headers)
        assert res.status_code == 200
        assert res.json()["title"] == "Grandma's Curry"

        # Create recipe via top-level endpoint
        res = await ac.post("/api/v1/recipes", json={
            "family_id": family_id,
            "title": "Second Recipe",
            "ingredients": {"main": "rice"},
            "instructions": "Boil"
        }, headers=headers)
        assert res.status_code == 201
        recipe2_id = res.json()["id"]

        # Update recipe
        res = await ac.put(f"/api/v1/recipes/{recipe2_id}", json={
            "title": "Updated Recipe",
            "cooking_time": 30
        }, headers=headers)
        assert res.status_code == 200
        assert res.json()["title"] == "Updated Recipe"
        assert res.json()["cooking_time"] == 30

        # Delete recipe (needs moderator)
        res = await ac.delete(f"/api/v1/recipes/{recipe_id}", headers=mod_headers)
        assert res.status_code == 204

        # Verify deletion
        res = await ac.get(f"/api/v1/recipes/{recipe_id}", headers=headers)
        assert res.status_code == 404


@pytest.mark.asyncio
async def test_migration_crud_lifecycle(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "mig-crud-c@test.com", "Contributor", db_session)
        mod_token = await get_token_for_role(ac, "mig-crud-m@test.com", "Moderator", db_session)
        headers = {"Authorization": f"Bearer {contrib_token}"}
        mod_headers = {"Authorization": f"Bearer {mod_token}"}

        # Create family first
        res = await ac.post("/api/v1/families", json={
            "name": "Migration Family"
        }, headers=headers)
        family_id = res.json()["id"]

        # Create migration
        res = await ac.post(f"/api/v1/families/{family_id}/migrations", json={
            "migration_title": "Great Migration",
            "from_location": "Punjab",
            "to_location": "Delhi",
            "year": 1947,
            "reason": "Partition",
            "story": "A long journey"
        }, headers=headers)
        assert res.status_code == 201
        migration = res.json()
        migration_id = migration["id"]
        assert migration["migration_title"] == "Great Migration"
        assert migration["from_location"] == "Punjab"

        # List under family
        res = await ac.get(f"/api/v1/families/{family_id}/migrations", headers=headers)
        assert res.status_code == 200
        assert len(res.json()) == 1

        # List all migrations
        res = await ac.get("/api/v1/migrations", headers=headers)
        assert res.status_code == 200
        assert len(res.json()) == 1

        # Get by id
        res = await ac.get(f"/api/v1/migrations/{migration_id}", headers=headers)
        assert res.status_code == 200
        assert res.json()["from_location"] == "Punjab"

        # Update migration
        res = await ac.put(f"/api/v1/migrations/{migration_id}", json={
            "story": "Updated story",
            "year": 1948
        }, headers=headers)
        assert res.status_code == 200
        assert res.json()["story"] == "Updated story"

        # Delete migration (needs moderator)
        res = await ac.delete(f"/api/v1/migrations/{migration_id}", headers=mod_headers)
        assert res.status_code == 204

        # Verify deletion
        res = await ac.get(f"/api/v1/migrations/{migration_id}", headers=headers)
        assert res.status_code == 404


@pytest.mark.asyncio
async def test_recipe_permission_denied_for_visitor(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "recipe-perm@test.com", "Contributor", db_session)
        visitor_token = await get_token_for_role(ac, "recipe-visitor@test.com", "Visitor", db_session)
        contrib_headers = {"Authorization": f"Bearer {contrib_token}"}
        visitor_headers = {"Authorization": f"Bearer {visitor_token}"}

        # Create family
        res = await ac.post("/api/v1/families", json={"name": "Perm Family"}, headers=contrib_headers)
        family_id = res.json()["id"]

        # Create recipe
        res = await ac.post(f"/api/v1/families/{family_id}/recipes", json={
            "family_id": family_id,
            "title": "Perm Recipe",
            "ingredients": {"test": "data"}
        }, headers=contrib_headers)
        recipe_id = res.json()["id"]

        # Top-level GET recipes should be denied for Visitor
        res = await ac.get("/api/v1/recipes", headers=visitor_headers)
        assert res.status_code == 403

        # Top-level GET recipe by id should be denied for Visitor
        res = await ac.get(f"/api/v1/recipes/{recipe_id}", headers=visitor_headers)
        assert res.status_code == 403

        # Top-level POST should be denied for Visitor
        res = await ac.post("/api/v1/recipes", json={
            "family_id": family_id,
            "title": "Bad Recipe"
        }, headers=visitor_headers)
        assert res.status_code == 403

        # PUT should be denied for Visitor
        res = await ac.put(f"/api/v1/recipes/{recipe_id}", json={"title": "Hacked"}, headers=visitor_headers)
        assert res.status_code == 403

        # DELETE should be denied for Visitor
        res = await ac.delete(f"/api/v1/recipes/{recipe_id}", headers=visitor_headers)
        assert res.status_code == 403


@pytest.mark.asyncio
async def test_migration_permission_denied_for_visitor(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "mig-perm-c@test.com", "Contributor", db_session)
        visitor_token = await get_token_for_role(ac, "mig-perm-v@test.com", "Visitor", db_session)
        contrib_headers = {"Authorization": f"Bearer {contrib_token}"}
        visitor_headers = {"Authorization": f"Bearer {visitor_token}"}

        # Create family + migration
        res = await ac.post("/api/v1/families", json={"name": "Mig Perm"}, headers=contrib_headers)
        family_id = res.json()["id"]
        res = await ac.post(f"/api/v1/families/{family_id}/migrations", json={
            "from_location": "A", "to_location": "B"
        }, headers=contrib_headers)
        migration_id = res.json()["id"]

        res = await ac.get("/api/v1/migrations", headers=visitor_headers)
        assert res.status_code == 403

        res = await ac.get(f"/api/v1/migrations/{migration_id}", headers=visitor_headers)
        assert res.status_code == 403

        res = await ac.put(f"/api/v1/migrations/{migration_id}", json={"story": "nope"}, headers=visitor_headers)
        assert res.status_code == 403

        res = await ac.delete(f"/api/v1/migrations/{migration_id}", headers=visitor_headers)
        assert res.status_code == 403


@pytest.mark.asyncio
async def test_recipe_delete_by_moderator(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "recipe-mod-c@test.com", "Contributor", db_session)
        mod_token = await get_token_for_role(ac, "recipe-mod@test.com", "Moderator", db_session)
        contrib_headers = {"Authorization": f"Bearer {contrib_token}"}
        mod_headers = {"Authorization": f"Bearer {mod_token}"}

        res = await ac.post("/api/v1/families", json={"name": "Mod Test"}, headers=contrib_headers)
        family_id = res.json()["id"]
        res = await ac.post(f"/api/v1/families/{family_id}/recipes", json={
            "family_id": family_id, "title": "Mod Recipe"
        }, headers=contrib_headers)
        recipe_id = res.json()["id"]

        # Moderator can delete
        res = await ac.delete(f"/api/v1/recipes/{recipe_id}", headers=mod_headers)
        assert res.status_code == 204


@pytest.mark.asyncio
async def test_migration_delete_by_moderator(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        contrib_token = await get_token_for_role(ac, "mig-mod-c@test.com", "Contributor", db_session)
        mod_token = await get_token_for_role(ac, "mig-mod@test.com", "Moderator", db_session)
        contrib_headers = {"Authorization": f"Bearer {contrib_token}"}
        mod_headers = {"Authorization": f"Bearer {mod_token}"}

        res = await ac.post("/api/v1/families", json={"name": "Mod Mig"}, headers=contrib_headers)
        family_id = res.json()["id"]
        res = await ac.post(f"/api/v1/families/{family_id}/migrations", json={
            "from_location": "X", "to_location": "Y"
        }, headers=contrib_headers)
        migration_id = res.json()["id"]

        res = await ac.delete(f"/api/v1/migrations/{migration_id}", headers=mod_headers)
        assert res.status_code == 204


@pytest.mark.asyncio
async def test_recipe_created_by_relationship(db_session: AsyncSession):
    """Verify created_by_relationship is populated on recipe list and detail endpoints."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        viewer_token = await get_token_for_role(ac, "recipe-crel-v@test.com", "Contributor", db_session)
        await get_token_for_role(ac, "recipe-crel-c@test.com", "Contributor", db_session)
        viewer_headers = {"Authorization": f"Bearer {viewer_token}"}

        viewer_user = (await db_session.execute(select(User).where(User.email == "recipe-crel-v@test.com"))).scalars().first()
        creator_user = (await db_session.execute(select(User).where(User.email == "recipe-crel-c@test.com"))).scalars().first()

        import uuid as uuid_mod
        from datetime import datetime, timezone

        res = await ac.post("/api/v1/families", json={"name": "RecipeRel"}, headers=viewer_headers)
        assert res.status_code == 201
        family_id = UUID(res.json()["id"])

        viewer_pid = uuid_mod.uuid4()
        creator_pid = uuid_mod.uuid4()
        db_session.add_all([
            Person(id=viewer_pid, family_id=family_id, first_name="ViewerSon",
                   gender=Gender.MALE, birth_year=1995, user_id=viewer_user.id,
                   created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
            Person(id=creator_pid, family_id=family_id, first_name="CreatorFather",
                   gender=Gender.MALE, birth_year=1965, user_id=creator_user.id,
                   created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        ])
        await db_session.flush()

        db_session.add(Relationship(parent_id=creator_pid, child_id=viewer_pid,
                                     relationship_type=ParentRelationshipType.BIOLOGICAL))

        viewer_fmid = uuid_mod.uuid4()
        creator_fmid = uuid_mod.uuid4()
        db_session.add_all([
            FamilyMember(id=viewer_fmid, family_id=family_id, user_id=viewer_user.id,
                         first_name="ViewerSon", relationship_type="self"),
            FamilyMember(id=creator_fmid, family_id=family_id, user_id=creator_user.id,
                         first_name="CreatorFather", relationship_type="father"),
        ])
        await db_session.commit()

        res = await ac.post("/api/v1/recipes", json={
            "family_id": str(family_id), "title": "Rel Recipe",
            "created_by_member_id": str(creator_fmid),
            "ingredients": {"a": "b"}, "instructions": "cook",
        }, headers=viewer_headers)
        assert res.status_code == 201
        recipe_id = res.json()["id"]

        res = await ac.post("/api/v1/recipes", json={
            "family_id": str(family_id), "title": "Own Recipe",
            "created_by_member_id": str(viewer_fmid),
            "ingredients": {"x": "y"}, "instructions": "bake",
        }, headers=viewer_headers)
        assert res.status_code == 201

        res = await ac.get(f"/api/v1/families/{family_id}/recipes", headers=viewer_headers)
        assert res.status_code == 200
        recipes = sorted(res.json(), key=lambda r: r["title"])
        assert len(recipes) == 2

        rel_recipe = next(r for r in recipes if r["title"] == "Rel Recipe")
        own_recipe = next(r for r in recipes if r["title"] == "Own Recipe")

        assert rel_recipe.get("created_by_relationship") is not None
        assert "Papa" in rel_recipe["created_by_relationship"] or "Father" in rel_recipe["created_by_relationship"]
        assert own_recipe.get("created_by_relationship") is None

        res = await ac.get(f"/api/v1/recipes/{recipe_id}", headers=viewer_headers)
        assert res.status_code == 200
        rel_single = res.json().get("created_by_relationship")
        assert rel_single is not None
        assert "Papa" in rel_single or "Father" in rel_single


@pytest.mark.asyncio
async def test_migration_created_by_relationship(db_session: AsyncSession):
    """Verify created_by_relationship is populated on migration list and detail endpoints."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        viewer_token = await get_token_for_role(ac, "mig-crel-v@test.com", "Contributor", db_session)
        await get_token_for_role(ac, "mig-crel-c@test.com", "Contributor", db_session)
        viewer_headers = {"Authorization": f"Bearer {viewer_token}"}

        viewer_user = (await db_session.execute(select(User).where(User.email == "mig-crel-v@test.com"))).scalars().first()
        creator_user = (await db_session.execute(select(User).where(User.email == "mig-crel-c@test.com"))).scalars().first()

        import uuid as uuid_mod
        from datetime import datetime, timezone

        res = await ac.post("/api/v1/families", json={"name": "MigRel"}, headers=viewer_headers)
        assert res.status_code == 201
        family_id = UUID(res.json()["id"])

        viewer_pid = uuid_mod.uuid4()
        creator_pid = uuid_mod.uuid4()
        db_session.add_all([
            Person(id=viewer_pid, family_id=family_id, first_name="MigViewerSon",
                   gender=Gender.MALE, birth_year=1995, user_id=viewer_user.id,
                   created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
            Person(id=creator_pid, family_id=family_id, first_name="MigCreatorFather",
                   gender=Gender.MALE, birth_year=1965, user_id=creator_user.id,
                   created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        ])
        await db_session.flush()

        db_session.add(Relationship(parent_id=creator_pid, child_id=viewer_pid,
                                     relationship_type=ParentRelationshipType.BIOLOGICAL))
        await db_session.commit()

        res = await ac.post(f"/api/v1/families/{family_id}/migrations", json={
            "migration_title": "Father's Migration",
            "from_location": "Village", "to_location": "City",
            "person_id": str(creator_pid),
        }, headers=viewer_headers)
        assert res.status_code == 201
        migration_id = res.json()["id"]

        res = await ac.post(f"/api/v1/families/{family_id}/migrations", json={
            "migration_title": "My Migration",
            "from_location": "Town", "to_location": "Metro",
            "person_id": str(viewer_pid),
        }, headers=viewer_headers)
        assert res.status_code == 201

        res = await ac.get(f"/api/v1/families/{family_id}/migrations", headers=viewer_headers)
        assert res.status_code == 200
        migrations = sorted(res.json(), key=lambda m: m.get("migration_title", ""))
        assert len(migrations) == 2

        rel_mig = next(m for m in migrations if m.get("migration_title") == "Father's Migration")
        own_mig = next(m for m in migrations if m.get("migration_title") == "My Migration")

        assert rel_mig.get("created_by_relationship") is not None
        assert "Papa" in rel_mig["created_by_relationship"] or "Father" in rel_mig["created_by_relationship"]
        assert own_mig.get("created_by_relationship") is None

        res = await ac.get(f"/api/v1/migrations/{migration_id}", headers=viewer_headers)
        assert res.status_code == 200
        rel_single = res.json().get("created_by_relationship")
        assert rel_single is not None
        assert "Papa" in rel_single or "Father" in rel_single
