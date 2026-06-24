import uuid
from datetime import datetime, timezone
from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, func

from app.models.milestone import MilestoneDefinition, UserMilestone, MilestoneProgress
from app.models.auth import AuditEvent


class MilestoneService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_definitions(self) -> Sequence[MilestoneDefinition]:
        query = await self.db.execute(
            select(MilestoneDefinition).order_by(MilestoneDefinition.sort_order)
        )
        return query.scalars().all()

    async def get_user_progress(self, user_id: uuid.UUID) -> list[MilestoneProgress]:
        query = await self.db.execute(
            select(MilestoneProgress).where(MilestoneProgress.user_id == user_id)
        )
        return list(query.scalars().all())

    async def get_user_achievements(self, user_id: uuid.UUID) -> list[UserMilestone]:
        query = await self.db.execute(
            select(UserMilestone)
            .where(UserMilestone.user_id == user_id)
            .order_by(UserMilestone.achieved_at.desc())
        )
        return list(query.scalars().all())

    async def record_action(self, user_id: uuid.UUID, action_type: str) -> None:
        query = await self.db.execute(
            select(MilestoneProgress).where(
                and_(
                    MilestoneProgress.user_id == user_id,
                    MilestoneProgress.action_type == action_type,
                )
            )
        )
        progress = query.scalars().first()

        if progress:
            progress.count += 1
            progress.last_updated = datetime.now(timezone.utc)
            self.db.add(progress)
        else:
            progress = MilestoneProgress(
                id=uuid.uuid4(),
                user_id=user_id,
                action_type=action_type,
                count=1,
            )
            self.db.add(progress)

        await self.db.commit()

    async def check_and_award(self, user_id: uuid.UUID) -> list[UserMilestone]:
        definitions = await self.get_all_definitions()
        progress_list = await self.get_user_progress(user_id)
        achieved = await self.get_user_achievements(user_id)
        achieved_milestone_ids = {a.milestone_id for a in achieved}

        progress_map: dict[str, int] = {}
        for p in progress_list:
            progress_map[p.action_type] = p.count

        new_achievements: list[UserMilestone] = []

        for definition in definitions:
            if definition.id in achieved_milestone_ids:
                continue

            criteria = definition.criteria
            required_action = criteria.get("action_type")
            required_count = criteria.get("count", 0)
            current_count = progress_map.get(required_action, 0)
            progress_pct = min(100.0, (current_count / required_count) * 100.0) if required_count > 0 else 0.0

            if current_count >= required_count:
                milestone_entry = UserMilestone(
                    id=uuid.uuid4(),
                    user_id=user_id,
                    milestone_id=definition.id,
                    achieved_at=datetime.now(timezone.utc),
                    progress_pct=100.0,
                )
                self.db.add(milestone_entry)

                audit_evt = AuditEvent(
                    id=uuid.uuid4(),
                    actor=str(user_id),
                    event="milestone_achieved",
                    metadata_json={
                        "user_id": str(user_id),
                        "milestone_id": str(definition.id),
                        "milestone_code": definition.code,
                    },
                )
                self.db.add(audit_evt)
                new_achievements.append(milestone_entry)
            else:
                existing = await self.db.execute(
                    select(UserMilestone).where(
                        and_(
                            UserMilestone.user_id == user_id,
                            UserMilestone.milestone_id == definition.id,
                        )
                    )
                )
                existing_entry = existing.scalars().first()
                if existing_entry:
                    existing_entry.progress_pct = progress_pct
                    self.db.add(existing_entry)

        if new_achievements:
            await self.db.commit()

        return new_achievements
