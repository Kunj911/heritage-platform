import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID

from app.main import app
from app.models.auth import User
from app.models.notifications import Notification, NotificationPreference, NotificationEvent
from app.services.notifications import NotificationService
from app.services.notification_worker import process_notification_events
from app.tests.test_contributions import get_token_for_role

@pytest.mark.asyncio
async def test_notification_preferences_endpoints(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "notif-pref@example.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        # 1. Get default preferences
        res_get = await ac.get("/api/v1/notifications/preferences", headers=headers)
        assert res_get.status_code == 200
        pref = res_get.json()
        assert pref["email_enabled"] is True
        assert pref["in_app_enabled"] is True
        assert pref["digest_frequency"] == "instant"

        # 2. Update preferences
        res_patch = await ac.patch(
            "/api/v1/notifications/preferences",
            json={
                "email_enabled": False,
                "digest_frequency": "daily",
                "quiet_hours_start": "23:00",
                "quiet_hours_end": "07:00",
                "categories_disabled": ["security_alert"]
            },
            headers=headers
        )
        assert res_patch.status_code == 200
        pref_updated = res_patch.json()
        assert pref_updated["email_enabled"] is False
        assert pref_updated["digest_frequency"] == "daily"
        assert pref_updated["quiet_hours_start"] == "23:00"
        assert pref_updated["categories_disabled"] == ["security_alert"]

        # 3. Test validation error (invalid time format)
        res_invalid = await ac.patch(
            "/api/v1/notifications/preferences",
            json={"quiet_hours_start": "25:00"},
            headers=headers
        )
        assert res_invalid.status_code == 422

@pytest.mark.asyncio
async def test_notifications_dispatch_and_inbox_operations(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "notif-inbox@example.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        # Get current user ID
        user_query = await db_session.execute(select(User).where(User.email == "notif-inbox@example.com"))
        user = user_query.scalars().first()
        user_id = str(user.id)

        # 1. Trigger Notification Event (via NotificationService)
        service = NotificationService(db_session)
        await service.trigger_event(
            event_type="contribution_approved",
            payload={
                "user_id": user_id,
                "title": "Red Fort Approved",
                "message": "Your proposed Red Fort edit has been approved.",
                "priority": "high",
                "action_url": "/dashboard/contributions/1"
            }
        )

        # Verify event was written
        evt_query = await db_session.execute(select(NotificationEvent).where(NotificationEvent.processed == False))
        events = evt_query.scalars().all()
        assert len(events) == 1

        # 2. Run Background worker to dispatch
        await process_notification_events(db_session)

        # Verify event processed
        evt_query2 = await db_session.execute(select(NotificationEvent).where(NotificationEvent.processed == True))
        processed_events = evt_query2.scalars().all()
        assert len(processed_events) == 1

        # 3. Fetch notifications via API
        res_notif = await ac.get("/api/v1/notifications", headers=headers)
        assert res_notif.status_code == 200
        notifications = res_notif.json()
        assert len(notifications) == 1
        notif_id = notifications[0]["id"]
        assert notifications[0]["title"] == "Red Fort Approved"
        assert notifications[0]["status"] == "unread"

        # 4. Get unread count
        res_count = await ac.get("/api/v1/notifications/unread-count", headers=headers)
        assert res_count.status_code == 200
        assert res_count.json()["unread_count"] == 1

        # 5. Mark as read
        res_read = await ac.patch(f"/api/v1/notifications/{notif_id}/read", headers=headers)
        assert res_read.status_code == 200
        assert res_read.json()["status"] == "read"

        # Verify unread count is now 0
        res_count2 = await ac.get("/api/v1/notifications/unread-count", headers=headers)
        assert res_count2.json()["unread_count"] == 0

        # 6. Delete notification
        res_del = await ac.delete(f"/api/v1/notifications/{notif_id}", headers=headers)
        assert res_del.status_code == 204

        # Verify it no longer returns in standard list
        res_list = await ac.get("/api/v1/notifications", headers=headers)
        assert len(res_list.json()) == 0
