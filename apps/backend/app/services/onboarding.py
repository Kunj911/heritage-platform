import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.models.auth import User, AuditEvent
from app.models.family_tree import Person, Gender
from app.models.family import Family, FamilyMember
from app.core.exceptions import ValidationException, NotFoundException
from app.services.user_linking import UserLinkingService


class OnboardingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.linking_service = UserLinkingService(db)

    async def create_family_and_profile(
        self,
        user: User,
        family_name: str,
        first_name: str,
        last_name: Optional[str] = None,
        gender: str = "other",
        birth_year: Optional[int] = None,
        origin_culture: Optional[str] = None,
        primary_language: Optional[str] = None,
    ) -> dict:
        if user.onboarding_completed:
            raise ValidationException("User has already completed onboarding")

        family = Family(
            id=uuid.uuid4(),
            name=family_name,
            origin_culture=origin_culture,
            primary_language=primary_language,
            created_by=user.id,
        )
        self.db.add(family)
        await self.db.flush()

        gender_enum = Gender.MALE if gender == "male" else Gender.FEMALE if gender == "female" else Gender.OTHER

        person = Person(
            id=uuid.uuid4(),
            family_id=family.id,
            user_id=user.id,
            first_name=first_name,
            last_name=last_name,
            gender=gender_enum,
            birth_year=birth_year,
            living_status=True,
        )
        self.db.add(person)
        await self.db.flush()

        member = FamilyMember(
            id=uuid.uuid4(),
            family_id=family.id,
            user_id=user.id,
            person_id=person.id,
            first_name=first_name,
            last_name=last_name,
            relationship_type="self",
            birth_year=birth_year,
            generation=0,
            verification_status="verified",
            approved_by=user.id,
            approved_at=datetime.now(timezone.utc),
        )
        self.db.add(member)

        user.linked_person_id = person.id
        user.active_family_id = family.id
        user.joined_family_at = datetime.now(timezone.utc)
        user.onboarding_completed = True

        # Upgrade from Visitor to Family Member role
        from app.models.auth import Role, user_roles
        role_query = await self.db.execute(
            select(Role).where(Role.name == "Family Member")
        )
        family_member_role = role_query.scalars().first()
        if family_member_role:
            visitor_query = await self.db.execute(
                select(Role).where(Role.name == "Visitor")
            )
            visitor_role = visitor_query.scalars().first()
            if visitor_role and visitor_role in user.roles:
                user.roles.remove(visitor_role)
            if family_member_role not in user.roles:
                user.roles.append(family_member_role)

        audit = AuditEvent(
            id=uuid.uuid4(),
            actor=str(user.id),
            event="onboarding_family_created",
            metadata_json={
                "user_id": str(user.id),
                "family_id": str(family.id),
                "person_id": str(person.id),
                "family_name": family_name,
            },
        )
        self.db.add(audit)
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        return {
            "family_id": str(family.id),
            "person_id": str(person.id),
            "member_id": str(member.id),
            "family_name": family.name,
        }

    async def join_family(
        self,
        user: User,
        family_id: str,
        first_name: str,
        last_name: Optional[str] = None,
        gender: str = "other",
        birth_year: Optional[int] = None,
        relationship_to_head: str = "member",
    ) -> dict:
        if user.onboarding_completed:
            raise ValidationException("User has already completed onboarding")

        family_uuid = uuid.UUID(family_id) if isinstance(family_id, str) else family_id
        family_query = await self.db.execute(
            select(Family).where(Family.id == family_uuid)
        )
        family = family_query.scalars().first()
        if not family:
            raise NotFoundException("Family not found")

        gender_enum = Gender.MALE if gender == "male" else Gender.FEMALE if gender == "female" else Gender.OTHER

        person = Person(
            id=uuid.uuid4(),
            family_id=family.id,
            user_id=user.id,
            first_name=first_name,
            last_name=last_name,
            gender=gender_enum,
            birth_year=birth_year,
            living_status=True,
        )
        self.db.add(person)
        await self.db.flush()

        member = FamilyMember(
            id=uuid.uuid4(),
            family_id=family.id,
            user_id=user.id,
            person_id=person.id,
            first_name=first_name,
            last_name=last_name,
            relationship_type=relationship_to_head,
            birth_year=birth_year,
            generation=None,
            verification_status="pending",
        )
        self.db.add(member)

        user.linked_person_id = person.id
        user.active_family_id = family.id
        user.joined_family_at = datetime.now(timezone.utc)
        user.onboarding_completed = True

        from app.models.auth import Role, user_roles
        role_query = await self.db.execute(
            select(Role).where(Role.name == "Family Member")
        )
        family_member_role = role_query.scalars().first()
        if family_member_role:
            visitor_query = await self.db.execute(
                select(Role).where(Role.name == "Visitor")
            )
            visitor_role = visitor_query.scalars().first()
            if visitor_role and visitor_role in user.roles:
                user.roles.remove(visitor_role)
            if family_member_role not in user.roles:
                user.roles.append(family_member_role)

        audit = AuditEvent(
            id=uuid.uuid4(),
            actor=str(user.id),
            event="onboarding_family_joined",
            metadata_json={
                "user_id": str(user.id),
                "family_id": str(family.id),
                "person_id": str(person.id),
                "family_name": family.name,
            },
        )
        self.db.add(audit)
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        return {
            "family_id": str(family.id),
            "person_id": str(person.id),
            "member_id": str(member.id),
            "family_name": family.name,
            "verification_status": member.verification_status,
        }

    async def get_onboarding_status(self, user: User) -> dict:
        family = None
        person = None
        if user.active_family_id:
            family_query = await self.db.execute(
                select(Family).where(Family.id == user.active_family_id)
            )
            family = family_query.scalars().first()
        if user.linked_person_id:
            person_query = await self.db.execute(
                select(Person).where(Person.id == user.linked_person_id)
            )
            person = person_query.scalars().first()

        return {
            "onboarding_completed": user.onboarding_completed,
            "linked_person_id": str(user.linked_person_id) if user.linked_person_id else None,
            "active_family_id": str(user.active_family_id) if user.active_family_id else None,
            "active_family_name": family.name if family else None,
            "person_name": f"{person.first_name} {person.last_name or ''}".strip() if person else None,
            "joined_family_at": user.joined_family_at.isoformat() if user.joined_family_at else None,
        }

    async def search_families(self, query: str, limit: int = 10) -> list[dict]:
        stmt = select(Family).where(Family.name.ilike(f"%{query}%")).limit(limit)
        result = await self.db.execute(stmt)
        families = result.scalars().all()
        return [
            {
                "id": str(f.id),
                "name": f.name,
                "origin_culture": f.origin_culture,
                "primary_language": f.primary_language,
                "member_count": len(f.members) if f.members else 0,
            }
            for f in families
        ]
