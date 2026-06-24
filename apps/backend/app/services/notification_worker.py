# apps/backend/app/services/notification_worker.py

import logging
import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete

from app.models.notifications import (
    NotificationEvent,
    Notification,
    NotificationPreference,
    NotificationDelivery,
    NotificationTemplate
)
from app.models.auth import User
from app.services.notifications import EmailSenderService, DEFAULT_TEMPLATES

logger = logging.getLogger("app.notifications")

def is_in_quiet_hours(pref: NotificationPreference) -> bool:
    """
    Checks if current UTC time falls within the user's configured quiet hours.
    Quiet hours format: "HH:MM" (24-hour UTC).
    """
    if not pref.quiet_hours_start or not pref.quiet_hours_end:
        return False
    try:
        now_time = datetime.now(timezone.utc).time()
        start_h, start_m = map(int, pref.quiet_hours_start.split(":"))
        end_h, end_m = map(int, pref.quiet_hours_end.split(":"))

        start = now_time.replace(hour=start_h, minute=start_m, second=0, microsecond=0)
        end = now_time.replace(hour=end_h, minute=end_m, second=0, microsecond=0)

        if start <= end:
            return start <= now_time <= end
        else: # quiet hours wrap around midnight (e.g. 22:00 to 08:00)
            return now_time >= start or now_time <= end
    except Exception as e:
        logger.error(f"Error checking quiet hours: {e}")
        return False

async def process_notification_events(db: AsyncSession):
    """
    Worker task that fetches unprocessed notification events, reads preferences,
    and schedules or dispatches deliveries.
    """
    logger.info("Running notification dispatcher worker...")
    
    # Query all unprocessed events
    stmt = select(NotificationEvent).where(NotificationEvent.processed == False).limit(20)
    res = await db.execute(stmt)
    events = res.scalars().all()

    for event in events:
        logger.info(f"Processing event id: {event.id} ({event.event_type})")
        payload = event.payload
        user_id_str = payload.get("user_id")
        
        if not user_id_str:
            logger.warning(f"No user_id found in payload for event {event.id}. Skipping.")
            event.processed = True
            continue

        try:
            user_uuid = uuid.UUID(user_id_str)
        except ValueError:
            logger.warning(f"Invalid user_id format in payload: {user_id_str}. Skipping.")
            event.processed = True
            continue

        # Get recipient profile
        user_stmt = select(User).where(User.id == user_uuid)
        user_res = await db.execute(user_stmt)
        user = user_res.scalars().first()
        if not user:
            logger.warning(f"User {user_uuid} not found. Skipping.")
            event.processed = True
            continue

        # Fetch or create user preferences
        pref_stmt = select(NotificationPreference).where(NotificationPreference.user_id == user_uuid)
        pref_res = await db.execute(pref_stmt)
        pref = pref_res.scalars().first()
        
        if not pref:
            # Create default preferences
            pref = NotificationPreference(
                id=uuid.uuid4(),
                user_id=user_uuid,
                email_enabled=True,
                in_app_enabled=True,
                digest_frequency="instant",
                categories_disabled=[]
            )
            db.add(pref)
            await db.flush()

        # Check if category is disabled
        if event.event_type in pref.categories_disabled:
            logger.info(f"Notification type {event.event_type} is disabled by user {user.email}. Skipping.")
            event.processed = True
            continue

        # If in quiet hours, delay processing (leave processed = False for retry)
        if is_in_quiet_hours(pref):
            logger.info(f"User {user.email} is in quiet hours. Delaying notification delivery.")
            continue

        # Compile Title and Message Templates
        title_str = payload.get("title", "Registry Update")
        message_str = payload.get("message", "A system update has occurred.")
        action_url_str = payload.get("action_url")

        # Create In-App Notification
        if pref.in_app_enabled:
            in_app_notification = Notification(
                id=uuid.uuid4(),
                user_id=user.id,
                title=title_str,
                message=message_str,
                notification_type=event.event_type,
                priority=payload.get("priority", "normal"),
                status="unread",
                action_url=action_url_str
            )
            db.add(in_app_notification)
            await db.flush()

            # Record In-App Delivery Tracking
            delivery_in_app = NotificationDelivery(
                id=uuid.uuid4(),
                notification_id=in_app_notification.id,
                channel="in_app",
                status="delivered",
                sent_at=datetime.now(timezone.utc),
                delivered_at=datetime.now(timezone.utc)
            )
            db.add(delivery_in_app)

        # Create Email Notification
        if pref.email_enabled:
            # Load template
            tpl_name = event.event_type
            tpl_stmt = select(NotificationTemplate).where(NotificationTemplate.name == tpl_name)
            tpl_res = await db.execute(tpl_stmt)
            tpl = tpl_res.scalars().first()

            subject = title_str
            html_body = f"<html><body><p>{message_str}</p></body></html>"
            plain_body = message_str

            if tpl:
                try:
                    # Format dynamic fields
                    fmt_args = {**payload, "display_name": getattr(user, "display_name", user.email)}
                    subject = tpl.subject_template.format(**fmt_args)
                    html_body = tpl.html_template.format(**fmt_args)
                    plain_body = tpl.plain_template.format(**fmt_args)
                except Exception as e:
                    logger.error(f"Failed to compile template {tpl_name}: {e}")

            # Register delivery
            delivery_email = NotificationDelivery(
                id=uuid.uuid4(),
                notification_id=in_app_notification.id if pref.in_app_enabled else uuid.uuid4(),
                channel="email",
                status="queued"
            )
            db.add(delivery_email)
            await db.flush()

            # Dispatch email synchronously or via worker thread
            ok = EmailSenderService.send_email(
                to_email=user.email,
                subject=subject,
                html_body=html_body,
                plain_body=plain_body
            )

            if ok:
                delivery_email.status = "delivered"
                delivery_email.sent_at = datetime.now(timezone.utc)
                delivery_email.delivered_at = datetime.now(timezone.utc)
            else:
                delivery_email.status = "failed"
                delivery_email.error_message = "SMTP connection failure"

        event.processed = True
    
    await db.commit()

async def notification_cleanup_job(db: AsyncSession):
    """
    Purges notifications marked as read or deleted that are older than 30 days.
    """
    logger.info("Running read/deleted notifications clean-up job...")
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    
    # Simple hard-purge of notifications older than 30 days
    stmt = delete(Notification).where(
        (Notification.status == "read") & (Notification.read_at < cutoff)
    )
    res = await db.execute(stmt)
    await db.commit()
    logger.info(f"Purged old read notifications.")
