import pytest
from unittest.mock import AsyncMock, patch
from fastapi import status
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.database import get_db

@pytest.mark.asyncio
async def test_health_live():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health/live")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "alive"}

@pytest.mark.asyncio
async def test_health_ready_all_healthy():
    mock_db = AsyncMock()
    mock_db.execute.return_value = None

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with patch("redis.asyncio.from_url") as mock_from_url:
        mock_redis = AsyncMock()
        mock_from_url.return_value = mock_redis
        mock_redis.ping.return_value = True

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            response = await ac.get("/health/ready")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "ready"
        assert data["checks"]["postgres"] == "healthy"
        assert data["checks"]["redis"] == "healthy"

    app.dependency_overrides.pop(get_db, None)

@pytest.mark.asyncio
async def test_health_ready_db_unhealthy():
    mock_db = AsyncMock()
    mock_db.execute.side_effect = Exception("DB Connection Refused")

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with patch("redis.asyncio.from_url") as mock_from_url:
        mock_redis = AsyncMock()
        mock_from_url.return_value = mock_redis
        mock_redis.ping.return_value = True

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            response = await ac.get("/health/ready")

        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        data = response.json()
        assert data["detail"]["status"] == "unready"
        assert data["detail"]["checks"]["postgres"] == "unhealthy"
        assert data["detail"]["checks"]["redis"] == "healthy"

    app.dependency_overrides.pop(get_db, None)

@pytest.mark.asyncio
async def test_health_ready_redis_unhealthy():
    mock_db = AsyncMock()
    mock_db.execute.return_value = None

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with patch("redis.asyncio.from_url") as mock_from_url:
        mock_redis = AsyncMock()
        mock_from_url.return_value = mock_redis
        mock_redis.ping.side_effect = Exception("Redis Connection Timeout")

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            response = await ac.get("/health/ready")

        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        data = response.json()
        assert data["detail"]["status"] == "unready"
        assert data["detail"]["checks"]["postgres"] == "healthy"
        assert data["detail"]["checks"]["redis"] == "unhealthy"

    app.dependency_overrides.pop(get_db, None)

