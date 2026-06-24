import pytest
import pytest_asyncio
import asyncio
import uuid
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.core.database import Base, get_db
from app.models.auth import Role, Permission
from app.main import app

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

@pytest.fixture(scope="session")
def event_loop():
    policy = asyncio.get_event_loop_policy()
    res_loop = policy.new_event_loop()
    yield res_loop
    res_loop.close()

@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSessionLocal() as session:
        async def override_get_db():
            yield session
        app.dependency_overrides[get_db] = override_get_db

        from app.core.config import settings as test_settings
        test_settings.TOKEN_REUSE_GRACE_SECONDS = 0
        from app.core.rate_limiter import reset_rate_limiter
        reset_rate_limiter()

        def _seed(sync_session):
            perm_data = [
                ("user.read", "Read user profile information"),
                ("user.create", "Create new users"),
                ("user.update", "Update user profile details"),
                ("user.delete", "Perform soft or hard delete of user accounts"),
                ("heritage.read", "Explore monument and intangible registry entries"),
                ("heritage.create", "Propose or register new heritage assets"),
                ("heritage.update", "Edit details of active heritage profiles"),
                ("heritage.delete", "Delete registry entries"),
                ("contribution.read", "View contribution status and details"),
                ("contribution.create", "Submit contributions"),
                ("contribution.update", "Modify draft contributions"),
                ("contribution.delete", "Revoke submitted contributions"),
                ("contribution.submit", "Submit contributions for review"),
                ("contribution.approve", "Approve contributions"),
                ("contribution.review", "Review contributions"),
                ("contribution.publish", "Publish contributions"),
                ("media.read", "View or retrieve media assets"),
                ("media.create", "Request upload paths and submit media attachments"),
                ("media.create.image", "Upload image files"),
                ("media.create.document", "Upload document files"),
                ("media.create.audio", "Upload audio files"),
                ("media.create.video", "Upload video files"),
                ("media.create.model_3d", "Upload 3D model files"),
                ("media.update", "Update file titles and tags"),
                ("media.delete", "Delete uploaded media files"),
                ("zone.manage", "Manage protected zones"),
                ("geofence.manage", "Manage geofences"),
                ("admin.access", "Access administrative dashboards and system metrics"),
                ("recipe.create", "Create family recipes"),
                ("recipe.read", "View family recipes"),
                ("recipe.update", "Update family recipes"),
                ("recipe.delete", "Delete family recipes"),
                ("migration.create", "Create family migration records"),
                ("migration.read", "View family migration records"),
                ("migration.update", "Update family migration records"),
                ("migration.delete", "Delete family migration records")
            ]
            perm_objs = {}
            for name, desc in perm_data:
                p = Permission(id=uuid.uuid4(), name=name, description=desc)
                sync_session.add(p)
                perm_objs[name] = p
            role_data = [
                ("Guest", "Default unauthenticated or guest scope", None),
                ("Visitor", "Standard registered viewer", "Guest"),
                ("Contributor", "Users permitted to upload and propose contributions", "Visitor"),
                ("Researcher", "Verified academics and heritage field researchers", "Contributor"),
                ("Moderator", "Regional moderation group members", "Researcher"),
                ("SiteAdministrator", "Heritage monument managers and local leads", "Moderator"),
                ("PlatformAdministrator", "System administrators and engineering staff", "SiteAdministrator"),
                ("SuperAdministrator", "Full system platform root owner", "PlatformAdministrator")
            ]
            role_objs = {}
            for role_name, desc, parent_name in role_data:
                parent_role = role_objs.get(parent_name) if parent_name else None
                r = Role(id=uuid.uuid4(), name=role_name, description=desc, parent_role=parent_role)
                sync_session.add(r)
                role_objs[role_name] = r
            sync_session.flush()
            guest = ["heritage.read", "media.read"]
            visitor = guest + ["user.read", "user.update"]
            contributor = visitor + ["contribution.create", "contribution.read", "contribution.update", "contribution.submit", "media.create", "media.create.image", "media.create.document", "media.create.audio", "media.create.video", "media.create.model_3d", "media.update", "heritage.create", "recipe.create", "recipe.read", "recipe.update", "migration.create", "migration.read", "migration.update"]
            researcher = contributor + ["heritage.create", "contribution.review"]
            moderator = researcher + ["heritage.update", "contribution.update", "contribution.delete", "contribution.approve", "contribution.publish", "media.delete", "zone.manage", "geofence.manage", "recipe.delete", "migration.delete"]
            site_admin = moderator + ["heritage.update", "heritage.delete", "user.read"]
            platform_admin = site_admin + ["user.create", "user.update", "user.delete", "admin.access"]
            super_admin = platform_admin
            mappings = [
                ("Guest", guest),
                ("Visitor", visitor),
                ("Contributor", contributor),
                ("Researcher", researcher),
                ("Moderator", moderator),
                ("SiteAdministrator", site_admin),
                ("PlatformAdministrator", platform_admin),
                ("SuperAdministrator", super_admin),
            ]
            from app.models.auth import role_permissions as rp_table
            for r_name, perm_names in mappings:
                r_obj = role_objs[r_name]
                for p_name in dict.fromkeys(perm_names):
                    p_obj = perm_objs[p_name]
                    sync_session.execute(rp_table.insert().values(role_id=r_obj.id, permission_id=p_obj.id))

            from app.models.registry import HeritageCategory, HeritageTag, Location, HistoricalPeriod
            cat_names = ["Fort", "Temple", "Oral Tradition", "Palace", "Museum", "Archaeological Site", "Garden"]
            for name in cat_names:
                cat = HeritageCategory(id=uuid.uuid4(), name=name, slug=name.lower().replace(" ", "-"), description=f"{name} category")
                sync_session.add(cat)

            tag_names = ["UNESCO World Heritage", "Ancient", "Medieval", "Colonial", "History"]
            for name in tag_names:
                tag = HeritageTag(id=uuid.uuid4(), name=name, slug=name.lower().replace(" ", "-"))
                sync_session.add(tag)

            loc = Location(id=uuid.uuid4(), country="India", city="New Delhi")
            sync_session.add(loc)

            periods = [
                ("Ancient", "Ancient era", 0),
                ("Medieval", "Medieval era", 1),
                ("Colonial", "Colonial era", 2),
                ("Modern", "Modern era", 3),
            ]
            for name, desc, ordering in periods:
                p = HistoricalPeriod(id=uuid.uuid4(), name=name, description=desc, ordering=ordering)
                sync_session.add(p)

            sync_session.commit()

        await session.run_sync(_seed)
        yield session

    app.dependency_overrides.pop(get_db, None)
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield app
    app.dependency_overrides.pop(get_db, None)
