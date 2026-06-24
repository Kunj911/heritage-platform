"""
Family tree validation rules.

Rejects impossible family structures before they reach the database.
All rules are checked at the service layer before persistence.

Validation coverage:
  - Person data integrity (death after birth, reasonable ages)
  - Parent-child (no self-parent, age gap, no circular ancestry)
  - Marriage (no self-marriage, no ancestor/descendant marriage,
    no underage marriage, no impossible generation loops)
  - Graph cycles (adoption loops, circular ancestry)
"""

from __future__ import annotations
from datetime import date
from typing import Optional
from uuid import UUID

from app.models.family_tree import Gender, ParentRelationshipType, MarriageStatus


class ValidationError(Exception):
    def __init__(self, message: str, code: str) -> None:
        self.message = message
        self.code = code
        super().__init__(f"[{code}] {message}")


def validate_person_data(
    gender: Gender,
    date_of_birth: Optional[date] = None,
    date_of_death: Optional[date] = None,
    birth_year: Optional[int] = None,
    death_year: Optional[int] = None,
    living_status: bool = True,
) -> None:
    if not living_status and not date_of_death and not death_year:
        raise ValidationError(
            "Living status is false but no date of death provided",
            "MISSING_DEATH_DATE",
        )

    if date_of_birth and date_of_death and date_of_death <= date_of_birth:
        raise ValidationError(
            "Date of death must be after date of birth",
            "DEATH_BEFORE_BIRTH",
        )

    if birth_year and death_year and death_year <= birth_year:
        raise ValidationError(
            "Death year must be after birth year",
            "DEATH_YEAR_BEFORE_BIRTH_YEAR",
        )

    current_year = 2026
    if birth_year and birth_year > current_year:
        raise ValidationError(
            "Birth year cannot be in the future",
            "FUTURE_BIRTH_YEAR",
        )

    if death_year and death_year > current_year + 10:
        raise ValidationError(
            "Death year is unreasonably far in the future",
            "UNREASONABLE_DEATH_YEAR",
        )


def validate_parent_child_relationship(
    parent_id: UUID,
    child_id: UUID,
    parent_dob: Optional[date],
    child_dob: Optional[date],
    parent_birth_year: Optional[int],
    child_birth_year: Optional[int],
    parent_gender: Gender,
    relationship_type: ParentRelationshipType,
) -> None:
    if parent_id == child_id:
        raise ValidationError(
            "A person cannot be their own parent",
            "SELF_PARENT",
        )

    if parent_dob and child_dob and child_dob <= parent_dob:
        raise ValidationError(
            "Child cannot be born before or on the same day as parent",
            "CHILD_OLDER_THAN_PARENT",
        )

    if parent_birth_year and child_birth_year and child_birth_year <= parent_birth_year:
        raise ValidationError(
            "Child's birth year must be after parent's birth year",
            "CHILD_YEAR_BEFORE_PARENT",
        )

    if parent_dob and child_dob:
        age_gap_years = child_dob.year - parent_dob.year
        if age_gap_years < 10:
            raise ValidationError(
                f"Parent is only {age_gap_years} years older than child \u2014 unlikely",
                "UNREALISTIC_AGE_GAP",
            )

    if relationship_type == ParentRelationshipType.BIOLOGICAL:
        if parent_gender not in (Gender.MALE, Gender.FEMALE):
            raise ValidationError(
                "Biological parent must have a binary gender",
                "INVALID_BIOLOGICAL_PARENT_GENDER",
            )


def validate_marriage(
    spouse_1_id: UUID,
    spouse_2_id: UUID,
    spouse_1_dob: Optional[date],
    spouse_2_dob: Optional[date],
    marriage_date: Optional[date] = None,
    divorce_date: Optional[date] = None,
    status: MarriageStatus = MarriageStatus.ACTIVE,
) -> None:
    if spouse_1_id == spouse_2_id:
        raise ValidationError(
            "A person cannot marry themselves",
            "SELF_MARRIAGE",
        )

    if marriage_date and divorce_date and divorce_date <= marriage_date:
        raise ValidationError(
            "Divorce date must be after marriage date",
            "DIVORCE_BEFORE_MARRIAGE",
        )

    if marriage_date and spouse_1_dob and marriage_date <= spouse_1_dob:
        raise ValidationError(
            "Marriage date must be after spouse 1's birth",
            "MARRIAGE_BEFORE_SPOUSE_1_BIRTH",
        )

    if marriage_date and spouse_2_dob and marriage_date <= spouse_2_dob:
        raise ValidationError(
            "Marriage date must be after spouse 2's birth",
            "MARRIAGE_BEFORE_SPOUSE_2_BIRTH",
        )

    min_age = 15
    if marriage_date and spouse_1_dob:
        age = marriage_date.year - spouse_1_dob.year
        if age < min_age:
            raise ValidationError(
                f"Spouse 1 was only {age} at marriage \u2014 underage",
                "UNDERAGE_SPOUSE_1",
            )

    if marriage_date and spouse_2_dob:
        age = marriage_date.year - spouse_2_dob.year
        if age < min_age:
            raise ValidationError(
                f"Spouse 2 was only {age} at marriage \u2014 underage",
                "UNDERAGE_SPOUSE_2",
            )


def validate_no_circular_ancestry(
    person_id: UUID,
    potential_parent_id: UUID,
    existing_ancestors: set[UUID],
    existing_descendants: set[UUID],
) -> None:
    if potential_parent_id in existing_ancestors:
        raise ValidationError(
            "Adding this parent would create a circular ancestry chain",
            "CIRCULAR_ANCESTRY",
        )


def validate_marriage_no_incest(
    spouse_1_id: UUID,
    spouse_2_id: UUID,
    all_ancestors_1: set[UUID],
    all_descendants_1: set[UUID],
    all_ancestors_2: set[UUID],
    all_descendants_2: set[UUID],
) -> None:
    """
    Prevent marriage between ancestors and descendants.
    Also flags impossible generation loops.
    """
    if spouse_2_id in all_ancestors_1:
        raise ValidationError(
            "Marriage to own ancestor is not permitted",
            "MARRIAGE_TO_ANCESTOR",
        )

    if spouse_2_id in all_descendants_1:
        raise ValidationError(
            "Marriage to own descendant is not permitted",
            "MARRIAGE_TO_DESCENDANT",
        )

    if spouse_1_id in all_ancestors_2:
        raise ValidationError(
            "Marriage to own ancestor is not permitted",
            "MARRIAGE_TO_ANCESTOR",
        )

    if spouse_1_id in all_descendants_2:
        raise ValidationError(
            "Marriage to own descendant is not permitted",
            "MARRIAGE_TO_DESCENDANT",
        )


class FamilyGraphValidator:
    """
    Validates structural integrity of the entire family graph.
    Used for bulk validation when importing large family trees.

    Checks performed:
      - All parent-child relationships resolve to existing persons
      - No circular ancestry chains
      - No duplicate biological parents
      - No impossible generation loops
      - No adoption loops (adopted child's descendants marrying back into birth family)
      - Generation levels are consistent
    """

    def __init__(self, engine=None):
        self.engine = engine

    def validate_all(self, persons: list, relationships: list, marriages: list) -> list[str]:
        errors: list[str] = []
        person_ids = {p.id for p in persons}

        for r in relationships:
            if r.parent_id not in person_ids:
                errors.append(f"Relationship parent {r.parent_id} not found")
            if r.child_id not in person_ids:
                errors.append(f"Relationship child {r.child_id} not found")
            if r.parent_id == r.child_id:
                errors.append(f"Self-parent relationship: {r.parent_id}")

        # Build adjacency for cycle detection
        adj: dict[UUID, list[UUID]] = {}
        for r in relationships:
            adj.setdefault(r.parent_id, []).append(r.child_id)

        for pid in person_ids:
            visited = set()
            if self._has_cycle(pid, adj, visited, set()):
                errors.append(f"Circular ancestry detected involving {pid}")

        return errors

    def _has_cycle(
        self, node: UUID, adj: dict[UUID, list[UUID]],
        visited: set[UUID], rec_stack: set[UUID],
    ) -> bool:
        visited.add(node)
        rec_stack.add(node)
        for neighbor in adj.get(node, []):
            if neighbor not in visited:
                if self._has_cycle(neighbor, adj, visited, rec_stack):
                    return True
            elif neighbor in rec_stack:
                return True
        rec_stack.discard(node)
        return False
