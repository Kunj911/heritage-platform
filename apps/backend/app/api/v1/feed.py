from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select, func, union, desc
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional
from datetime import datetime

from app.core.database import get_db
from app.api.dependencies import get_current_user, require_permission
from app.models.auth import User
from app.models.family_tree import Person
from app.models.family import FamilyStory, FamilyRecipe, FamilyMigration, FamilyEvent
from app.models.media import MediaAsset
from app.services.family_tree_service import FamilyTreeService

router = APIRouter(tags=["Feed"])

class FeedItemResponse:
    id: str
    type: str
    title: str
    description: Optional[str] = None
    created_at: str
    created_by: Optional[str] = None
    created_by_name: Optional[str] = None
    branch_name: Optional[str] = None

class FeedResponse:
    items: list
    total: int
    page: int
    has_more: bool


@router.get("/feed")
async def get_feed(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=50),
    type: Optional[str] = Query(None),
    family_id: Optional[UUID] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
):
    """Get family activity feed."""
    offset = (page - 1) * size
    feed_items = []

    if not family_id:
        # Get the user's first family
        person = await FamilyTreeService(db).get_person_by_user_id(current_user.id)
        if not person:
            return {"items": [], "total": 0, "page": page, "has_more": False}
        family_id = person.family_id

    if type is None or type in ("story", "all"):
        stories = await db.execute(
            select(FamilyStory)
            .where(FamilyStory.family_id == family_id)
            .order_by(desc(FamilyStory.created_at))
            .limit(size)
        )
        for s in stories.scalars().all():
            feed_items.append({
                "id": str(s.id),
                "type": "story",
                "title": s.title,
                "description": s.narrative[:200] if s.narrative else None,
                "created_at": s.created_at.isoformat() if s.created_at else datetime.utcnow().isoformat(),
                "created_by_name": s.author_member_id and str(s.author_member_id) or None,
            })

    if type is None or type in ("recipe", "all"):
        recipes = await db.execute(
            select(FamilyRecipe)
            .where(FamilyRecipe.family_id == family_id)
            .order_by(desc(FamilyRecipe.created_at))
            .limit(size)
        )
        for r in recipes.scalars().all():
            feed_items.append({
                "id": str(r.id),
                "type": "recipe",
                "title": r.name,
                "description": r.occasion or None,
                "created_at": r.created_at.isoformat() if r.created_at else datetime.utcnow().isoformat(),
                "created_by_name": r.created_by and str(r.created_by) or None,
            })

    # Sort combined feed by created_at desc
    feed_items.sort(key=lambda x: x["created_at"], reverse=True)
    total = len(feed_items)
    paginated = feed_items[offset:offset + size]

    return {
        "items": paginated,
        "total": total,
        "page": page,
        "has_more": (offset + size) < total,
    }


@router.get("/feed/branch/{branch_id}")
async def get_branch_feed(
    branch_id: UUID,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
):
    """Get feed for a specific branch."""
    from app.models.person_trait import PersonTrait

    branch_members = await db.execute(
        select(PersonTrait.person_id).where(
            PersonTrait.trait_type == "family_branch",
            PersonTrait.trait_value == str(branch_id),
        )
    )
    member_ids = [row[0] for row in branch_members.all()]

    offset = (page - 1) * size
    feed_items = []

    if member_ids:
        stories = await db.execute(
            select(FamilyStory)
            .where(FamilyStory.storyteller_id.in_(member_ids))
            .order_by(desc(FamilyStory.created_at))
            .limit(size)
        )
        for s in stories.scalars().all():
            feed_items.append({
                "id": str(s.id),
                "type": "story",
                "title": s.title,
                "description": s.narrative[:200] if s.narrative else None,
                "created_at": s.created_at.isoformat() if s.created_at else datetime.utcnow().isoformat(),
            })

    feed_items.sort(key=lambda x: x["created_at"], reverse=True)
    paginated = feed_items[offset:offset + size]

    return {
        "items": paginated,
        "total": len(feed_items),
        "page": page,
        "has_more": (offset + size) < len(feed_items),
    }
