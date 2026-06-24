import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.models.auth import User, AuditEvent
from app.models.family_tree import Person, Gender
from app.models.family import FamilyMember, Family
from app.core.exceptions import NotFoundException, ValidationException


class UserLinkingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def link_user_to_person(
        self,
        user: User,
        person_id: uuid.UUID,
        family_id: uuid.UUID,
    ) -> User:
        person_query = await self.db.execute(
            select(Person).where(Person.id == person_id, Person.family_id == family_id)
        )
        person = person_query.scalars().first()
        if not person:
            raise NotFoundException("Person not found in this family")

        if person.user_id and person.user_id != user.id:
            raise ValidationException("This person is already linked to another user")

        if user.linked_person_id and user.linked_person_id != person_id:
            old_person_query = await self.db.execute(
                select(Person).where(Person.id == user.linked_person_id)
            )
            old_person = old_person_query.scalars().first()
            if old_person:
                old_person.user_id = None
                self.db.add(old_person)

        person.user_id = user.id
        user.linked_person_id = person_id
        user.active_family_id = family_id

        member_query = await self.db.execute(
            select(FamilyMember).where(
                FamilyMember.family_id == family_id,
                FamilyMember.person_id == person_id,
            )
        )
        member = member_query.scalars().first()
        if member:
            member.user_id = user.id

        audit = AuditEvent(
            id=uuid.uuid4(),
            actor=str(user.id),
            event="user_linked_to_person",
            metadata_json={
                "user_id": str(user.id),
                "person_id": str(person_id),
                "family_id": str(family_id),
            },
        )
        self.db.add(audit)
        self.db.add(person)
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def unlink_user(self, user: User) -> User:
        if not user.linked_person_id:
            raise ValidationException("User is not linked to any person")

        person_query = await self.db.execute(
            select(Person).where(Person.id == user.linked_person_id)
        )
        person = person_query.scalars().first()
        if person:
            person.user_id = None
            self.db.add(person)

        user.linked_person_id = None
        user.active_family_id = None

        audit = AuditEvent(
            id=uuid.uuid4(),
            actor=str(user.id),
            event="user_unlinked_from_person",
            metadata_json={"user_id": str(user.id)},
        )
        self.db.add(audit)
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def get_linked_person(self, user: User) -> Optional[Person]:
        if not user.linked_person_id:
            return None
        person_query = await self.db.execute(
            select(Person).where(Person.id == user.linked_person_id)
        )
        return person_query.scalars().first()

    async def get_active_family(self, user: User) -> Optional[Family]:
        if not user.active_family_id:
            return None
        family_query = await self.db.execute(
            select(Family).where(Family.id == user.active_family_id)
        )
        return family_query.scalars().first()

    async def get_family_membership(self, user: User, family_id: uuid.UUID) -> Optional[FamilyMember]:
        if not user.linked_person_id:
            return None
        member_query = await self.db.execute(
            select(FamilyMember).where(
                FamilyMember.family_id == family_id,
                FamilyMember.person_id == user.linked_person_id,
            )
        )
        return member_query.scalars().first()
