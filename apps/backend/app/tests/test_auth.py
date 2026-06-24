import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.main import app
from app.models.auth import User, Role
from app.api.dependencies import require_role, require_permission
from fastapi import APIRouter, Depends, status

test_router = APIRouter(prefix="/test-auth-dependencies", tags=["test"])

@test_router.get("/moderator")
async def moderator_route_view(user: User = Depends(require_role("Moderator"))):
    return {"user": user.email}

@test_router.get("/heritage-create")
async def heritage_create_route_view(user: User = Depends(require_permission("heritage.create"))):
    return {"user": user.email}

app.include_router(test_router)


async def register_and_verify(db_session: AsyncSession, ac: AsyncClient, email: str, password: str = "SecurePassword123!"):
    res = await ac.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert res.status_code == 201
    stmt = select(User).where(User.email == email)
    res_db = await db_session.execute(stmt)
    user = res_db.scalars().first()
    user.email_verified = True
    db_session.add(user)
    await db_session.commit()


@pytest.mark.asyncio
async def test_registration_success(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health/live")
        assert response.status_code == 200

        reg_payload = {
            "email": "testuser@example.com",
            "password": "SecurePassword123!",
            "first_name": "Test",
            "last_name": "User"
        }
        res = await ac.post("/api/v1/auth/register", json=reg_payload)
        assert res.status_code == 201
        data = res.json()
        assert data["email"] == "testuser@example.com"
        assert data["status"] == "active"
        assert "id" in data

        stmt = select(User).where(User.email == "testuser@example.com")
        res_db = await db_session.execute(stmt)
        user = res_db.scalars().first()
        assert user is not None
        assert user.first_name == "Test"
        assert len(user.roles) == 1
        assert user.roles[0].name == "Visitor"


@pytest.mark.asyncio
async def test_registration_invalid_password(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.post("/api/v1/auth/register", json={
            "email": "short@example.com",
            "password": "Short1!"
        })
        assert res.status_code == 422

        res = await ac.post("/api/v1/auth/register", json={
            "email": "nodigits@example.com",
            "password": "NoDigitsPasswordSpecial!"
        })
        assert res.status_code == 422

        res = await ac.post("/api/v1/auth/register", json={
            "email": "weak@example.com",
            "password": "heritageplatform123"
        })
        assert res.status_code == 422


@pytest.mark.asyncio
async def test_login_and_refresh_rotation(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await register_and_verify(db_session, ac, "loginuser@example.com")

        login_res = await ac.post("/api/v1/auth/login", json={
            "email": "loginuser@example.com",
            "password": "SecurePassword123!"
        })
        assert login_res.status_code == 200

        cookies = login_res.cookies
        access_token = cookies["access_token"]
        refresh_token = cookies["refresh_token"]

        headers = {"Authorization": f"Bearer {access_token}"}
        me_res = await ac.get("/api/v1/auth/me", headers=headers)
        assert me_res.status_code == 200
        profile = me_res.json()
        assert profile["email"] == "loginuser@example.com"
        assert "Visitor" in profile["roles"]

        ac.cookies.set("refresh_token", refresh_token)
        refresh_res = await ac.post("/api/v1/auth/refresh")
        assert refresh_res.status_code == 200
        new_cookies = refresh_res.cookies
        new_refresh = new_cookies["refresh_token"]

        ac.cookies.set("refresh_token", refresh_token)
        reuse_res = await ac.post("/api/v1/auth/refresh")
        assert reuse_res.status_code == 401

        ac.cookies.set("refresh_token", new_refresh)
        ref_fail = await ac.post("/api/v1/auth/refresh")
        assert ref_fail.status_code == 401


@pytest.mark.asyncio
async def test_logout_invalidates_session(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await register_and_verify(db_session, ac, "logoutuser@example.com")

        login_res = await ac.post("/api/v1/auth/login", json={
            "email": "logoutuser@example.com",
            "password": "SecurePassword123!"
        })
        refresh_token = login_res.cookies["refresh_token"]

        ac.cookies.set("refresh_token", refresh_token)
        logout_res = await ac.post("/api/v1/auth/logout")
        assert logout_res.status_code == 200

        ac.cookies.set("refresh_token", refresh_token)
        ref_res = await ac.post("/api/v1/auth/refresh")
        assert ref_res.status_code == 401


@pytest.mark.asyncio
async def test_rbac_and_permission_dependencies(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await register_and_verify(db_session, ac, "visitor@example.com")

        login_visitor = await ac.post("/api/v1/auth/login", json={
            "email": "visitor@example.com",
            "password": "SecurePassword123!"
        })
        visitor_token = login_visitor.cookies["access_token"]

        res_role = await ac.get(
            "/test-auth-dependencies/moderator",
            headers={"Authorization": f"Bearer {visitor_token}"}
        )
        assert res_role.status_code == 403

        res_perm = await ac.get(
            "/test-auth-dependencies/heritage-create",
            headers={"Authorization": f"Bearer {visitor_token}"}
        )
        assert res_perm.status_code == 403

        stmt = select(User).where(User.email == "visitor@example.com")
        db_res = await db_session.execute(stmt)
        user = db_res.scalars().first()

        stmt_role = select(Role).where(Role.name == "Moderator")
        role_res = await db_session.execute(stmt_role)
        mod_role = role_res.scalars().first()

        user.roles.append(mod_role)
        await db_session.commit()

        login_mod = await ac.post("/api/v1/auth/login", json={
            "email": "visitor@example.com",
            "password": "SecurePassword123!"
        })
        mod_token = login_mod.cookies["access_token"]

        res_role_ok = await ac.get(
            "/test-auth-dependencies/moderator",
            headers={"Authorization": f"Bearer {mod_token}"}
        )
        assert res_role_ok.status_code == 200
        assert res_role_ok.json() == {"user": "visitor@example.com"}

        res_perm_ok = await ac.get(
            "/test-auth-dependencies/heritage-create",
            headers={"Authorization": f"Bearer {mod_token}"}
        )
        assert res_perm_ok.status_code == 200


@pytest.mark.asyncio
async def test_register_requires_strong_password(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        weak_passwords = [
            "short1A!",
            "nouppercase123!",
            "NOLOWERCASE123!",
            "NoDigits!!!",
            "weakpassword123"
        ]
        for pw in weak_passwords:
            res = await ac.post("/api/v1/auth/register", json={
                "email": f"test_{hash(pw)}@example.com",
                "password": pw
            })
            assert res.status_code == 422, f"Expected 422 for password: {pw}"


@pytest.mark.asyncio
async def test_login_returns_cookie_not_json_token(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await register_and_verify(db_session, ac, "cookie_test@example.com")

        login_res = await ac.post("/api/v1/auth/login", json={
            "email": "cookie_test@example.com",
            "password": "SecurePassword123!"
        })
        assert login_res.status_code == 200
        body = login_res.json()
        assert "access_token" not in body
        assert "refresh_token" not in body
        cookies = login_res.cookies
        assert "access_token" in cookies
        assert "refresh_token" in cookies
        assert cookies["access_token"] != ""
        assert cookies["refresh_token"] != ""


@pytest.mark.asyncio
async def test_debug_refresh_endpoint_is_removed(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.post("/api/v1/auth/refresh/debug")
        assert res.status_code == 404


@pytest.mark.asyncio
async def test_rate_limit_login(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await register_and_verify(db_session, ac, "ratelimit@example.com")

        for _ in range(12):
            res = await ac.post("/api/v1/auth/login", json={
                "email": "ratelimit@example.com",
                "password": "SecurePassword123!"
            })
        assert res.status_code == 429
