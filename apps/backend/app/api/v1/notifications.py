import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, status, Response, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.auth import User
from app.models.notifications import Notification, NotificationPreference
from app.schemas.notifications import (
    NotificationResponse,
    NotificationPreferenceResponse,
    NotificationPreferenceUpdate
)

router = APIRouter(prefix="/notifications", tags=["Notifications & Messaging"])

# List user notifications
@router.get("", response_model=list[NotificationResponse], status_code=status.HTTP_200_OK)
async def list_notifications(
    status_filter: Optional[str] = Query(None, alias="status"),
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> list[NotificationResponse]:
    stmt = select(Notification).where(
        (Notification.user_id == current_user.id) & (Notification.deleted_at.is_(None))
    )
    if status_filter:
        stmt = stmt.where(Notification.status == status_filter)
    
    stmt = stmt.order_by(Notification.created_at.desc()).limit(limit).offset(offset)
    res = await db.execute(stmt)
    notifications = res.scalars().all()
    return [NotificationResponse.model_validate(n) for n in notifications]

# Get unread count
@router.get("/unread-count", status_code=status.HTTP_200_OK)
async def get_unread_count(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict[str, int]:
    stmt = select(Notification).where(
        (Notification.user_id == current_user.id) & 
        (Notification.status == "unread") & 
        (Notification.deleted_at.is_(None))
    )
    res = await db.execute(stmt)
    unread_count = len(res.scalars().all())
    return {"unread_count": unread_count}

# Mark as read
@router.patch("/{id}/read", response_model=NotificationResponse, status_code=status.HTTP_200_OK)
async def mark_as_read(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> NotificationResponse:
    stmt = select(Notification).where(
        (Notification.id == id) & 
        (Notification.user_id == current_user.id) & 
        (Notification.deleted_at.is_(None))
    )
    res = await db.execute(stmt)
    n = res.scalars().first()
    if not n:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Notification not found")
    
    n.status = "read"
    n.read_at = datetime.now(timezone.utc)
    await db.commit()
    return NotificationResponse.model_validate(n)

# Mark all as read
@router.patch("/read-all", status_code=status.HTTP_200_OK)
async def mark_all_read(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict[str, str]:
    stmt = update(Notification).where(
        (Notification.user_id == current_user.id) & 
        (Notification.status == "unread") & 
        (Notification.deleted_at.is_(None))
    ).values(status="read", read_at=datetime.now(timezone.utc))
    
    await db.execute(stmt)
    await db.commit()
    return {"status": "success", "message": "All notifications marked as read"}

# Delete notification
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Response:
    stmt = select(Notification).where(
        (Notification.id == id) & 
        (Notification.user_id == current_user.id)
    )
    res = await db.execute(stmt)
    n = res.scalars().first()
    if not n:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Notification not found")
    
    # Soft delete
    n.deleted_at = datetime.now(timezone.utc)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# Get Preferences
@router.get("/preferences", response_model=NotificationPreferenceResponse, status_code=status.HTTP_200_OK)
async def get_preferences(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> NotificationPreferenceResponse:
    stmt = select(NotificationPreference).where(NotificationPreference.user_id == current_user.id)
    res = await db.execute(stmt)
    pref = res.scalars().first()
    
    if not pref:
        # Create default
        pref = NotificationPreference(
            id=uuid.uuid4(),
            user_id=current_user.id,
            email_enabled=True,
            in_app_enabled=True,
            digest_frequency="instant",
            categories_disabled=[]
        )
        db.add(pref)
        await db.commit()
        
    return NotificationPreferenceResponse.model_validate(pref)

# Update Preferences
@router.patch("/preferences", response_model=NotificationPreferenceResponse, status_code=status.HTTP_200_OK)
async def update_preferences(
    payload: NotificationPreferenceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> NotificationPreferenceResponse:
    stmt = select(NotificationPreference).where(NotificationPreference.user_id == current_user.id)
    res = await db.execute(stmt)
    pref = res.scalars().first()
    
    if not pref:
        pref = NotificationPreference(
            id=uuid.uuid4(),
            user_id=current_user.id,
            email_enabled=True,
            in_app_enabled=True,
            digest_frequency="instant",
            categories_disabled=[]
        )
        db.add(pref)
        await db.flush()

    if payload.email_enabled is not None:
        pref.email_enabled = payload.email_enabled
    if payload.in_app_enabled is not None:
        pref.in_app_enabled = payload.in_app_enabled
    if payload.digest_frequency is not None:
        pref.digest_frequency = payload.digest_frequency
    if payload.quiet_hours_start is not None:
        pref.quiet_hours_start = payload.quiet_hours_start
    if payload.quiet_hours_end is not None:
        pref.quiet_hours_end = payload.quiet_hours_end
    if payload.categories_disabled is not None:
        pref.categories_disabled = payload.categories_disabled

    await db.commit()
    return NotificationPreferenceResponse.model_validate(pref)


# ---- Push Notification Subscriptions (PWA) ----

from pydantic import BaseModel

class PushSubscriptionCreate(BaseModel):
    endpoint: str
    keys: dict  # { p256dh: str, auth: str }


@router.post("/push/subscribe", status_code=status.HTTP_201_CREATED)
async def subscribe_push(
    payload: PushSubscriptionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Register a push notification subscription for PWA."""
    stmt = select(NotificationPreference).where(
        NotificationPreference.user_id == current_user.id
    )
    result = await db.execute(stmt)
    pref = result.scalars().first()
    if not pref:
        pref = NotificationPreference(user_id=current_user.id)
        db.add(pref)

    # Add subscription to existing list
    subscriptions = pref.push_subscriptions or []
    subscriptions.append({
        "endpoint": payload.endpoint,
        "keys": payload.keys,
        "subscribed_at": datetime.utcnow().isoformat(),
    })
    pref.push_subscriptions = subscriptions
    await db.commit()
    return {"status": "subscribed"}


@router.delete("/push/subscribe", status_code=status.HTTP_204_NO_CONTENT)
async def unsubscribe_push(
    endpoint: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove push notification subscription."""
    stmt = select(NotificationPreference).where(
        NotificationPreference.user_id == current_user.id
    )
    result = await db.execute(stmt)
    pref = result.scalars().first()
    if pref and pref.push_subscriptions:
        pref.push_subscriptions = [
            sub for sub in pref.push_subscriptions
            if sub.get("endpoint") != endpoint
        ]
        await db.commit()
    return None


# ---- Heritage Notification Triggers ----

from datetime import date, timedelta
from app.models.family_tree import Person

@router.get("/birthdays", status_code=status.HTTP_200_OK)
async def get_upcoming_birthdays(
    family_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get upcoming birthdays among family members."""
    today = date.today()
    stmt = select(Person).where(
        Person.birth_year.isnot(None),
        Person.living_status == True,
    )
    if family_id:
        stmt = stmt.where(Person.family_id == family_id)
    result = await db.execute(stmt)
    persons = result.scalars().all()
    birthdays = []
    for p in persons:
        if p.birth_date:
            bday = p.birth_date.replace(year=today.year)
            if 0 <= (bday - today).days <= 30:
                birthdays.append({
                    "person_id": str(p.id),
                    "full_name": f"{p.first_name} {p.last_name or ''}".strip(),
                    "birth_date": bday.isoformat(),
                    "days_until": (bday - today).days,
                })
    return {"birthdays": birthdays}


@router.get("/anniversaries", status_code=status.HTTP_200_OK)
async def get_upcoming_anniversaries(
    family_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get upcoming marriage anniversaries."""
    from app.models.family_tree import Marriage
    today = date.today()
    stmt = select(Marriage, Person).join(
        Person, Marriage.spouse_a_id == Person.id
    ).where(
        Marriage.marriage_date.isnot(None),
    )
    if family_id:
        stmt = stmt.where(Person.family_id == family_id)
    result = await db.execute(stmt)
    rows = result.all()
    anniversaries = []
    for marriage, person in rows:
        anniv_date = marriage.marriage_date.replace(year=today.year)
        if 0 <= (anniv_date - today).days <= 30:
            anniversaries.append({
                "marriage_id": str(marriage.id),
                "spouse_a": f"{person.first_name} {person.last_name or ''}".strip(),
                "anniversary_date": anniv_date.isoformat(),
                "years": today.year - marriage.marriage_date.year,
                "days_until": (anniv_date - today).days,
            })
    return {"anniversaries": anniversaries}
