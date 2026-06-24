"""
Viewer-Centric Relationship Service.

Wraps the RelationshipEngine with viewer-specific operations:
- get_relationship(viewer_id, target_id) → label, type, etc.
- get_relationship_path(viewer_id, target_id) → e.g., You → Father → Chacha
- get_relationship_filters(viewer_id) → dynamic filter list
- get_relationship_drawer(viewer_id, target_id) → full drawer data
"""

from __future__ import annotations
from uuid import UUID
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family_tree import Person
from app.models.family import FamilyStory, FamilyRecipe, FamilyMigration
from app.services.family_tree_service import FamilyTreeService
from app.schemas.viewer import (
    RelationshipPathStep,
    RelationshipPathResponse,
    RelationshipDrawerPerson,
    RelationshipDrawerContent,
    RelationshipDrawerResponse,
)


RELATIONSHIP_CATEGORIES = [
    {"name": "direct_ancestors", "label": "Direct Ancestors", "types": ["father", "mother", "paternal_grandfather", "paternal_grandmother", "maternal_grandfather", "maternal_grandmother", "great_grandparent", "ancestor"]},
    {"name": "parents", "label": "Parents", "types": ["father", "mother"]},
    {"name": "siblings", "label": "Siblings", "types": ["elder_brother", "elder_sister", "younger_brother", "younger_sister"]},
    {"name": "children", "label": "Children", "types": ["son", "daughter"]},
    {"name": "grandchildren", "label": "Grandchildren", "types": ["grandson", "granddaughter", "great_grandson", "great_granddaughter", "descendant"]},
    {"name": "paternal_relatives", "label": "Paternal Relatives", "types": ["paternal_uncle_elder", "paternal_uncle_younger", "paternal_aunt", "paternal_grandfather", "paternal_grandmother"]},
    {"name": "maternal_relatives", "label": "Maternal Relatives", "types": ["maternal_uncle", "maternal_aunt", "maternal_grandfather", "maternal_grandmother"]},
    {"name": "uncles_aunts", "label": "Uncles & Aunts", "types": ["maternal_uncle", "maternal_aunt", "paternal_uncle_elder", "paternal_uncle_younger", "paternal_aunt"]},
    {"name": "cousins", "label": "Cousins", "types": ["first_cousin", "first_cousin_once_removed", "second_cousin", "second_cousin_once_removed", "cousin"]},
    {"name": "nieces_nephews", "label": "Nieces & Nephews", "types": ["nephew", "niece", "nibling"]},
    {"name": "marriage_relations", "label": "Marriage Relations", "types": ["husband", "wife", "father_in_law", "mother_in_law", "child_in_law", "brother_in_law", "sister_in_law"]},
    {"name": "extended_family", "label": "Extended Family", "types": []},
]


class ViewerRelationshipService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.tree_service = FamilyTreeService(db)

    async def resolve_viewer_person(self, user_id: UUID, family_id: UUID) -> Optional[Person]:
        """Find the Person record linked to the authenticated user in this family."""
        person = await self.tree_service.get_person_by_user_id(user_id)
        if person and person.family_id == family_id:
            return person
        return None

    async def get_relationship(
        self, viewer_id: UUID, target_id: UUID, family_id: UUID
    ) -> Optional[dict]:
        """Get relationship label from viewer to target."""
        engine = await self.tree_service.build_graph(family_id)
        result = engine.infer(viewer_id, target_id)
        return result.to_dict()

    async def get_relationship_path(
        self, viewer_id: UUID, target_id: UUID, family_id: UUID
    ) -> Optional[RelationshipPathResponse]:
        """Build the relationship path from viewer to target (e.g., You → Father → Chacha)."""
        engine = await self.tree_service.build_graph(family_id)
        viewer_node = engine.get_person(viewer_id)
        target_node = engine.get_person(target_id)
        if not viewer_node or not target_node:
            return None

        rel = engine.infer(viewer_id, target_id)

        # Build the path steps
        path_steps: list[RelationshipPathStep] = []
        lca_id, path_a, path_b = engine.find_lca(viewer_id, target_id)

        if lca_id:
            # path from viewer up to LCA
            for pid in path_a:
                p = engine.get_person(pid)
                if p and pid != viewer_id:
                    step_rel = engine.infer(viewer_id, pid)
                    path_steps.append(RelationshipPathStep(
                        person_id=pid,
                        full_name=p["full_name"],
                        gender=p["gender"].value if hasattr(p["gender"], "value") else str(p["gender"]),
                        relationship_to_viewer=step_rel.label,
                    ))
            # path from LCA down to target
            for pid in reversed(path_b):
                if pid != lca_id and pid != target_id and pid not in [s.person_id for s in path_steps]:
                    p = engine.get_person(pid)
                    if p:
                        step_rel = engine.infer(viewer_id, pid)
                        path_steps.append(RelationshipPathStep(
                            person_id=pid,
                            full_name=p["full_name"],
                            gender=p["gender"].value if hasattr(p["gender"], "value") else str(p["gender"]),
                            relationship_to_viewer=step_rel.label,
                        ))

        return RelationshipPathResponse(
            viewer_id=viewer_id,
            target_id=target_id,
            target_name=target_node["full_name"],
            target_photo_url=target_node["photo_url"],
            relationship_label=rel.label,
            relationship_type=rel.relationship_type,
            generation_difference=rel.generation_difference,
            blood_relation=rel.blood_relation,
            maternal_side=rel.maternal_side,
            via_spouse=rel.via_spouse,
            path=path_steps,
        )

    async def get_relationship_filters(
        self, viewer_id: UUID, family_id: UUID
    ) -> list[dict]:
        """Dynamically generate relationship filters based on viewer's tree position."""
        engine = await self.tree_service.build_graph(family_id)
        categories_map = {cat["name"]: {**cat, "persons": []} for cat in RELATIONSHIP_CATEGORIES}
        used_types: set[str] = set()

        for pid, pdata in engine.persons.items():
            if pid == viewer_id:
                continue
            rel = engine.infer(viewer_id, pid)
            used_types.add(rel.relationship_type)

            matched_cats = []
            for cat in RELATIONSHIP_CATEGORIES:
                if rel.relationship_type in cat["types"] or not cat["types"]:
                    matched_cats.append(cat["name"])

            entry = {
                "person_id": str(pid),
                "full_name": pdata["full_name"],
                "photo_url": pdata["photo_url"],
                "relationship_label": rel.label,
                "relationship_type": rel.relationship_type,
                "gender": pdata["gender"].value if hasattr(pdata["gender"], "value") else str(pdata["gender"]),
                "generation_difference": rel.generation_difference,
                "categories": matched_cats,
            }

            for cat_name in matched_cats:
                if cat_name in categories_map:
                    categories_map[cat_name]["persons"].append(entry)

        # Only include categories that have persons
        return [
            cat for cat in categories_map.values()
            if cat["persons"]
        ]

    async def get_relationship_drawer(
        self, viewer_id: UUID, target_id: UUID, family_id: UUID
    ) -> Optional[RelationshipDrawerResponse]:
        """Get full relationship drawer data for a target person."""
        engine = await self.tree_service.build_graph(family_id)
        viewer_node = engine.get_person(viewer_id)
        target_node = engine.get_person(target_id)
        if not viewer_node or not target_node:
            return None

        rel = engine.infer(viewer_id, target_id)

        # Build path
        path_steps: list[RelationshipPathStep] = []
        lca_id, path_a, path_b = engine.find_lca(viewer_id, target_id)
        if lca_id:
            for pid in path_a:
                p = engine.get_person(pid)
                if p and pid != viewer_id:
                    step_rel = engine.infer(viewer_id, pid)
                    path_steps.append(RelationshipPathStep(
                        person_id=pid,
                        full_name=p["full_name"],
                        gender=p["gender"].value if hasattr(p["gender"], "value") else str(p["gender"]),
                        relationship_to_viewer=step_rel.label,
                    ))
            for pid in reversed(path_b):
                if pid != lca_id and pid != target_id and pid not in [s.person_id for s in path_steps]:
                    p = engine.get_person(pid)
                    if p:
                        step_rel = engine.infer(viewer_id, pid)
                        path_steps.append(RelationshipPathStep(
                            person_id=pid,
                            full_name=p["full_name"],
                            gender=p["gender"].value if hasattr(p["gender"], "value") else str(p["gender"]),
                            relationship_to_viewer=step_rel.label,
                        ))

        # Get branch name
        branch_name = None
        from app.models.person_trait import PersonTrait
        trait_res = await self.db.execute(
            select(PersonTrait).where(
                PersonTrait.person_id == target_id,
                PersonTrait.trait_type == "family_branch",
            )
        )
        trait = trait_res.scalars().first()
        if trait:
            branch_name = trait.trait_value

        # Count stories, recipes, migrations
        person_record = await self.tree_service.get_person(target_id)
        story_count = 0
        recipe_count = 0
        migration_count = 0
        if person_record:
            if hasattr(person_record, 'stories') and person_record.stories:
                story_count = len(person_record.stories)
            else:
                s_res = await self.db.execute(
                    select(func.count(FamilyStory.id)).where(FamilyStory.storyteller_id == target_id)
                )
                story_count = s_res.scalar() or 0

            r_res = await self.db.execute(
                select(func.count(FamilyRecipe.id)).where(FamilyRecipe.created_by_member_id == target_id)
            )
            recipe_count = r_res.scalar() or 0

            m_res = await self.db.execute(
                select(func.count(FamilyMigration.id)).where(FamilyMigration.person_id == target_id)
            )
            migration_count = m_res.scalar() or 0

        person_info = RelationshipDrawerPerson(
            id=target_id,
            full_name=target_node["full_name"],
            photo_url=target_node["photo_url"],
            relationship_label=rel.label,
            relationship_type=rel.relationship_type,
            generation_difference=rel.generation_difference,
            branch_name=branch_name,
            living_status=person_record.living_status if person_record else True,
        )

        return RelationshipDrawerResponse(
            person=person_info,
            path=path_steps,
            content=RelationshipDrawerContent(
                story_count=story_count,
                recipe_count=recipe_count,
                migration_count=migration_count,
            ),
        )
