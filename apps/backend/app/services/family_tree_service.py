from __future__ import annotations
from uuid import UUID
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select, delete as sa_delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.family_tree import (
    Person, Relationship, Marriage,
    Gender, ParentRelationshipType, MarriageStatus,
)
from app.schemas.family_tree import (
    PersonCreate, PersonUpdate, PersonResponse,
    PersonDetailResponse, RelationshipCreate, RelationshipResponse,
    MarriageCreate, MarriageUpdate, MarriageResponse,
    FamilyTreeData, InferredRelationship, RelationshipResultResponse,
)
from app.services.relationship_engine import RelationshipEngine, compute_generations
from app.services.cache_service import relationship_cache
from app.validation.family_validator import (
    validate_person_data,
    validate_parent_child_relationship,
    validate_marriage,
    ValidationError,
)


class FamilyTreeService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ------------------------------------------------------------------
    # Persons
    # ------------------------------------------------------------------

    async def create_person(self, family_id: UUID, payload: PersonCreate) -> Person:
        validate_person_data(
            gender=payload.gender,
            date_of_birth=payload.date_of_birth,
            date_of_death=payload.date_of_death,
            birth_year=payload.birth_year,
            death_year=payload.death_year,
            living_status=payload.living_status,
        )
        person = Person(
            family_id=family_id,
            first_name=payload.first_name,
            middle_name=payload.middle_name,
            last_name=payload.last_name,
            nickname=payload.nickname,
            gender=payload.gender,
            date_of_birth=payload.date_of_birth,
            date_of_death=payload.date_of_death,
            living_status=payload.living_status,
            birth_year=payload.birth_year,
            death_year=payload.death_year,
            birth_place=payload.birth_place,
            death_place=payload.death_place,
            native_village=payload.native_village,
            photo_url=payload.photo_url,
            biography=payload.biography,
        )
        self.db.add(person)
        await self.db.flush()
        await relationship_cache.invalidate_family(family_id)
        return person

    async def get_person(self, person_id: UUID) -> Optional[Person]:
        result = await self.db.execute(
            select(Person)
            .options(
                selectinload(Person.parent_relationships),
                selectinload(Person.child_relationships),
                selectinload(Person.marriages_as_spouse_1),
                selectinload(Person.marriages_as_spouse_2),
            )
            .where(Person.id == person_id)
        )
        return result.scalars().first()

    async def update_person(self, person_id: UUID, payload: PersonUpdate) -> Optional[Person]:
        person = await self.get_person(person_id)
        if not person:
            return None
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(person, field, value)
        person.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await relationship_cache.invalidate_family(person.family_id)
        return person

    async def delete_person(self, person_id: UUID) -> bool:
        result = await self.db.execute(select(Person).where(Person.id == person_id))
        person = result.scalars().first()
        if not person:
            return False
        family_id = person.family_id
        await self.db.delete(person)
        await self.db.flush()
        await relationship_cache.invalidate_family(family_id)
        return True

    async def list_persons(self, family_id: UUID) -> list[Person]:
        result = await self.db.execute(
            select(Person)
            .where(Person.family_id == family_id)
            .order_by(Person.birth_year.asc().nulls_last(), Person.created_at.asc())
        )
        return list(result.scalars().all())

    async def get_person_by_user_id(self, user_id: UUID) -> Optional[Person]:
        result = await self.db.execute(
            select(Person).where(Person.user_id == user_id)
        )
        return result.scalars().first()

    async def get_person_detail(self, person_id: UUID) -> Optional[PersonDetailResponse]:
        person = await self.get_person(person_id)
        if not person:
            return None
        all_marriages = [
            *(person.marriages_as_spouse_1 or []),
            *(person.marriages_as_spouse_2 or []),
        ]
        return PersonDetailResponse(
            **PersonResponse.model_validate(person).model_dump(),
            parents=[RelationshipResponse.model_validate(r) for r in (person.parent_relationships or [])],
            children=[RelationshipResponse.model_validate(r) for r in (person.child_relationships or [])],
            marriages=[MarriageResponse.model_validate(m) for m in all_marriages],
        )

    # ------------------------------------------------------------------
    # Generation calculation (dynamic, not stored)
    # ------------------------------------------------------------------

    async def get_computed_generations(self, family_id: UUID) -> dict[UUID, int]:
        cached = await relationship_cache.get_generations(family_id)
        if cached:
            return {UUID(k): v for k, v in cached.items()}

        graph = await self.build_graph(family_id)
        generations = graph._generations if hasattr(graph, '_generations') else compute_generations(
            graph.persons, graph.parents
        )
        await relationship_cache.set_generations(
            family_id, {str(k): v for k, v in generations.items()}
        )
        return generations

    async def get_generation_for_person(self, person_id: UUID, family_id: UUID) -> Optional[int]:
        gens = await self.get_computed_generations(family_id)
        return gens.get(person_id)

    # ------------------------------------------------------------------
    # Relationships (parent-child)
    # ------------------------------------------------------------------

    async def create_relationship(self, payload: RelationshipCreate) -> Relationship:
        parent_result = await self.db.execute(select(Person).where(Person.id == payload.parent_id))
        parent = parent_result.scalars().first()
        child_result = await self.db.execute(select(Person).where(Person.id == payload.child_id))
        child = child_result.scalars().first()

        if not parent or not child:
            raise ValidationError("Parent or child not found", "PERSON_NOT_FOUND")

        validate_parent_child_relationship(
            parent_id=payload.parent_id,
            child_id=payload.child_id,
            parent_dob=parent.date_of_birth,
            child_dob=child.date_of_birth,
            parent_birth_year=parent.birth_year,
            child_birth_year=child.birth_year,
            parent_gender=parent.gender,
            relationship_type=payload.relationship_type,
        )

        existing = await self.db.execute(
            select(Relationship).where(
                Relationship.parent_id == payload.parent_id,
                Relationship.child_id == payload.child_id,
                Relationship.relationship_type == payload.relationship_type,
            )
        )
        if existing.scalars().first():
            raise ValidationError("This relationship already exists", "DUPLICATE_RELATIONSHIP")

        existing_children = await self._get_all_descendants(payload.child_id)
        if payload.parent_id in existing_children:
            raise ValidationError("Circular ancestry detected", "CIRCULAR_ANCESTRY")

        relationship = Relationship(
            parent_id=payload.parent_id,
            child_id=payload.child_id,
            relationship_type=payload.relationship_type,
        )
        self.db.add(relationship)
        await self.db.flush()

        family_id = parent.family_id
        await relationship_cache.invalidate_family(family_id)
        return relationship

    async def _get_all_descendants(self, person_id: UUID) -> set[UUID]:
        descendants: set[UUID] = set()
        result = await self.db.execute(
            select(Relationship.child_id).where(Relationship.parent_id == person_id)
        )
        children = {row[0] for row in result.all()}
        for child_id in children:
            if child_id not in descendants:
                descendants.add(child_id)
                descendants.update(await self._get_all_descendants(child_id))
        return descendants

    async def delete_relationship(self, relationship_id: UUID) -> bool:
        result = await self.db.execute(select(Relationship).where(Relationship.id == relationship_id))
        rel = result.scalars().first()
        if not rel:
            return False
        await self.db.delete(rel)
        await self.db.flush()
        return True

    async def list_relationships(self, family_id: UUID) -> list[Relationship]:
        person_ids_result = await self.db.execute(
            select(Person.id).where(Person.family_id == family_id)
        )
        person_ids = {row[0] for row in person_ids_result.all()}
        if not person_ids:
            return []

        result = await self.db.execute(
            select(Relationship).where(
                (Relationship.parent_id.in_(person_ids)) | (Relationship.child_id.in_(person_ids))
            )
        )
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # Marriages
    # ------------------------------------------------------------------

    async def create_marriage(self, payload: MarriageCreate) -> Marriage:
        spouse_1 = await self.get_person(payload.spouse_1_id)
        spouse_2 = await self.get_person(payload.spouse_2_id)
        if not spouse_1 or not spouse_2:
            raise ValidationError("One or both spouses not found", "PERSON_NOT_FOUND")

        validate_marriage(
            spouse_1_id=payload.spouse_1_id,
            spouse_2_id=payload.spouse_2_id,
            spouse_1_dob=spouse_1.date_of_birth,
            spouse_2_dob=spouse_2.date_of_birth,
            marriage_date=payload.marriage_date,
            divorce_date=payload.divorce_date,
            status=payload.status,
        )

        marriage = Marriage(
            spouse_1_id=payload.spouse_1_id,
            spouse_2_id=payload.spouse_2_id,
            marriage_date=payload.marriage_date,
            divorce_date=payload.divorce_date,
            status=payload.status,
        )
        self.db.add(marriage)
        await self.db.flush()
        await relationship_cache.invalidate_family(spouse_1.family_id)
        return marriage

    async def update_marriage(self, marriage_id: UUID, payload: MarriageUpdate) -> Optional[Marriage]:
        result = await self.db.execute(select(Marriage).where(Marriage.id == marriage_id))
        marriage = result.scalars().first()
        if not marriage:
            return None
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(marriage, field, value)
        marriage.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await relationship_cache.invalidate_family(marriage.spouse_1.family_id if hasattr(marriage, 'spouse_1') else None)
        return marriage

    async def delete_marriage(self, marriage_id: UUID) -> bool:
        result = await self.db.execute(select(Marriage).where(Marriage.id == marriage_id))
        marriage = result.scalars().first()
        if not marriage:
            return False
        await self.db.delete(marriage)
        await self.db.flush()
        return True

    async def list_marriages(self, family_id: UUID) -> list[Marriage]:
        person_ids_result = await self.db.execute(
            select(Person.id).where(Person.family_id == family_id)
        )
        person_ids = {row[0] for row in person_ids_result.all()}
        if not person_ids:
            return []

        result = await self.db.execute(
            select(Marriage).where(
                (Marriage.spouse_1_id.in_(person_ids)) | (Marriage.spouse_2_id.in_(person_ids))
            )
        )
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # Full tree data + relationship inference
    # ------------------------------------------------------------------

    async def get_family_tree(self, family_id: UUID) -> FamilyTreeData:
        persons = await self.list_persons(family_id)
        relationships = await self.list_relationships(family_id)
        marriages = await self.list_marriages(family_id)
        generations = await self.get_computed_generations(family_id)

        # Bulk-fetch branch traits
        from app.models.person_trait import PersonTrait
        from sqlalchemy import select
        trait_result = await self.db.execute(
            select(PersonTrait).where(
                PersonTrait.trait_type == "family_branch",
                PersonTrait.person_id.in_([p.id for p in persons]),
            )
        )
        branch_map: dict[UUID, str] = {
            t.person_id: t.trait_value for t in trait_result.scalars().all()
        }

        person_responses = []
        for p in persons:
            pr = PersonResponse.model_validate(p)
            pr.generation_level = generations.get(p.id)
            pr.branch_name = branch_map.get(p.id)
            person_responses.append(pr)

        return FamilyTreeData(
            persons=person_responses,
            relationships=[RelationshipResponse.model_validate(r) for r in relationships],
            marriages=[MarriageResponse.model_validate(m) for m in marriages],
        )

    async def build_graph(self, family_id: UUID) -> RelationshipEngine:
        """Build an in-memory RelationshipEngine from DB data."""
        persons = await self.list_persons(family_id)
        relationships = await self.list_relationships(family_id)
        marriages = await self.list_marriages(family_id)

        engine = RelationshipEngine()
        for p in persons:
            engine.add_person(
                p.id, p.first_name, p.last_name,
                p.gender, p.date_of_birth, p.birth_year, p.photo_url,
                nickname=p.nickname,
            )
        for r in relationships:
            engine.add_parent_child(r.parent_id, r.child_id, r.relationship_type)
        for m in marriages:
            engine.add_marriage(m.spouse_1_id, m.spouse_2_id)
        engine.build()
        return engine

    async def infer_relationships(
        self, family_id: UUID, from_person_id: UUID
    ) -> list[InferredRelationship]:
        """Infer relationships from from_person_id to all others in the family."""
        engine = await self.build_graph(family_id)
        source = engine.get_person(from_person_id)
        if not source:
            return []

        results: list[InferredRelationship] = []
        for pid, pdata in engine.persons.items():
            if pid == from_person_id:
                continue
            rel = engine.infer(from_person_id, pid)
            results.append(
                InferredRelationship(
                    person_id=pid,
                    full_name=pdata["full_name"],
                    relationship_label=rel.label,
                    relationship_type=rel.relationship_type,
                    gender=pdata["gender"],
                    generation_level=engine.get_generation(pid),
                    photo_url=pdata["photo_url"],
                )
            )

        results.sort(key=lambda r: (r.generation_level or 99, r.full_name))
        return results

    async def get_relationship_to_viewer(
        self, viewer_person_id: UUID, target_person_id: UUID, family_id: UUID
    ) -> Optional[InferredRelationship]:
        """Get relationship from viewer to a single target person."""
        engine = await self.build_graph(family_id)
        viewer_node = engine.get_person(viewer_person_id)
        if not viewer_node:
            return None
        rel = engine.infer(viewer_person_id, target_person_id)
        return InferredRelationship(
            person_id=target_person_id,
            full_name=engine.persons.get(target_person_id, {}).get("full_name", ""),
            relationship_label=rel.label,
            relationship_type=rel.relationship_type,
            gender=engine.persons.get(target_person_id, {}).get("gender", "other"),
            generation_level=engine.get_generation(target_person_id),
            photo_url=engine.persons.get(target_person_id, {}).get("photo_url"),
        )

    async def get_relationship_between(
        self, person_a_id: UUID, person_b_id: UUID
    ) -> Optional[RelationshipResultResponse]:
        """Get relationship between two specific persons, with caching."""
        person_a = await self.get_person(person_a_id)
        person_b = await self.get_person(person_b_id)
        if not person_a or not person_b:
            return None

        if person_a.family_id != person_b.family_id:
            return None

        family_id = person_a.family_id

        cached = await relationship_cache.get_relationship(family_id, person_a_id, person_b_id)
        if cached:
            return RelationshipResultResponse(**cached)

        engine = await self.build_graph(family_id)
        result = engine.infer(person_a_id, person_b_id)

        resp = RelationshipResultResponse(
            relationship=result.label,
            relationship_type=result.relationship_type,
            path_length=result.path_length,
            blood_relation=result.blood_relation,
            maternal_side=result.maternal_side,
            generation_difference=result.generation_difference,
            via_spouse=result.via_spouse,
        )

        await relationship_cache.set_relationship(
            family_id, person_a_id, person_b_id, resp.model_dump()
        )
        return resp
