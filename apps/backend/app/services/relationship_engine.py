"""
Relationship Intelligence Engine.

Store facts. Infer relationships. Never store derived relationships.

The engine operates entirely from graph relationships — parent-child edges
and marriage edges — to compute Indian kinship terms dynamically.

All relationship labels are derived at query time through graph traversal.
No Indian relationship names exist in the database.
"""

from __future__ import annotations
from collections import deque
from datetime import date
from typing import Optional
from uuid import UUID

from app.models.family_tree import Gender, ParentRelationshipType


# ---------------------------------------------------------------------------
# Data types returned by the engine
# ---------------------------------------------------------------------------

class RelationshipResult:
    """Complete result of a relationship inference."""

    def __init__(
        self,
        label: str,
        relationship_type: str,
        path_length: int,
        blood_relation: bool,
        maternal_side: Optional[bool],
        generation_difference: int,
        via_spouse: bool = False,
    ) -> None:
        self.label = label
        self.relationship_type = relationship_type
        self.path_length = path_length
        self.blood_relation = blood_relation
        self.maternal_side = maternal_side
        self.generation_difference = generation_difference
        self.via_spouse = via_spouse

    def to_dict(self) -> dict:
        return {
            "relationship": self.label,
            "relationship_type": self.relationship_type,
            "path_length": self.path_length,
            "blood_relation": self.blood_relation,
            "maternal_side": self.maternal_side,
            "generation_difference": self.generation_difference,
            "via_spouse": self.via_spouse,
        }


# ---------------------------------------------------------------------------
# Generation Calculator — always derived from the graph, never stored
# ---------------------------------------------------------------------------

def compute_generations(
    persons: dict[UUID, dict],
    children: dict[UUID, list[tuple[UUID, ParentRelationshipType]]],
    spouses: Optional[dict[UUID, list[UUID]]] = None,
) -> dict[UUID, int]:
    """
    Compute generation levels for every person in the graph.

    Algorithm:
    1. Identify persons who have no parents (not in `parents` dict keys).
    2. Among those, a TRUE root is one whose spouse (if any) also has no
       parents. An in-marrying spouse (has no parents but spouse does have
       parents) is NOT a root — they'll get gen via spouse alignment.
    3. BFS outward assigning generation +1 per child level.
    4. Remaining persons (spouses without children etc.) get gen via alignment
       in `build()`.
    """
    gen: dict[UUID, int] = {}
    spouses = spouses or {}

    children_flat: set[UUID] = set()
    for cid_list in children.values():
        for cid, _ in cid_list:
            children_flat.add(cid)

    no_parents = {pid for pid in persons if pid not in children_flat}

    # True roots: persons with no parents whose spouse (if any) also has no parents.
    # In-marrying spouses (with no parents but spouse has parents) are excluded.
    for pid in no_parents:
        if pid not in children:
            continue
        spouse_has_parents = any(
            sid in children_flat
            for sid in spouses.get(pid, [])
        )
        if not spouse_has_parents:
            gen[pid] = 0

    if not gen:
        return gen

    queue: deque[tuple[UUID, int]] = deque((pid, 0) for pid in gen)
    while queue:
        current, level = queue.popleft()
        for child_id, _ in children.get(current, []):
            if child_id not in gen:
                gen[child_id] = level + 1
                queue.append((child_id, level + 1))

    return gen


# ---------------------------------------------------------------------------
# Side determination
# ---------------------------------------------------------------------------

def is_paternal_ancestor(
    descendant_id: UUID,
    ancestor_id: UUID,
    parents: dict[UUID, list[tuple[UUID, ParentRelationshipType]]],
    persons: dict[UUID, dict],
) -> bool:
    """Determine if ancestor is on the paternal side (father's lineage)."""
    path = _path_to_root(descendant_id, parents)
    if ancestor_id not in path:
        return True

    idx = path.index(ancestor_id)
    if idx <= 0:
        return True

    for parent_id, _ in parents.get(descendant_id, []):
        p = persons.get(parent_id)
        if p and p.get("gender") == Gender.MALE:
            if ancestor_id in _path_to_root(parent_id, parents):
                return True

    return True


def _path_to_root(
    person_id: UUID,
    parents: dict[UUID, list[tuple[UUID, ParentRelationshipType]]],
) -> list[UUID]:
    path: list[UUID] = [person_id]
    visited: set[UUID] = {person_id}
    queue: deque[UUID] = deque([person_id])
    while queue:
        current = queue.popleft()
        for parent_id, _ in parents.get(current, []):
            if parent_id not in visited:
                visited.add(parent_id)
                path.append(parent_id)
                queue.append(parent_id)
    return path


# ---------------------------------------------------------------------------
# Relationship Intelligence Engine
# ---------------------------------------------------------------------------

class RelationshipEngine:
    """
    Core engine for inferring Indian relationship labels from a family graph.

    Usage:
        engine = RelationshipEngine()
        engine.add_person(id, ...)
        engine.add_parent_child(parent_id, child_id, type)
        engine.add_marriage(spouse_a, spouse_b)
        result = engine.infer(from_id, to_id)

    All computations are in-memory. The engine does not touch the database.
    """

    def __init__(self) -> None:
        self.persons: dict[UUID, dict] = {}
        self.parents: dict[UUID, list[tuple[UUID, ParentRelationshipType]]] = {}
        self.children: dict[UUID, list[tuple[UUID, ParentRelationshipType]]] = {}
        self.spouses: dict[UUID, list[UUID]] = {}
        self._generations: dict[UUID, int] = {}

    # ------------------------------------------------------------------
    # Graph construction
    # ------------------------------------------------------------------

    def add_person(
        self,
        person_id: UUID,
        first_name: str,
        last_name: Optional[str],
        gender: Gender,
        date_of_birth: Optional[date] = None,
        birth_year: Optional[int] = None,
        photo_url: Optional[str] = None,
        nickname: Optional[str] = None,
    ) -> None:
        self.persons[person_id] = {
            "id": person_id,
            "first_name": first_name,
            "last_name": last_name,
            "nickname": nickname,
            "gender": gender,
            "date_of_birth": date_of_birth,
            "birth_year": birth_year,
            "photo_url": photo_url,
            "full_name": f"{first_name} {last_name or ''}".strip(),
        }

    def add_parent_child(
        self, parent_id: UUID, child_id: UUID, rel_type: ParentRelationshipType
    ) -> None:
        self.parents.setdefault(child_id, []).append((parent_id, rel_type))
        self.children.setdefault(parent_id, []).append((child_id, rel_type))

    def add_marriage(self, person_a: UUID, person_b: UUID) -> None:
        self.spouses.setdefault(person_a, []).append(person_b)
        self.spouses.setdefault(person_b, []).append(person_a)

    def build(self) -> None:
        """Finalize graph and compute generations. Call after all data loaded."""
        self._generations = compute_generations(
            self.persons, self.children, self.spouses,
        )
        # Propagate generation from spouse to marriage-joiners with no children
        for pid, spouses_list in self.spouses.items():
            gen_p = self._generations.get(pid)
            if gen_p is None:
                continue
            for spouse_id in spouses_list:
                if spouse_id not in self._generations:
                    self._generations[spouse_id] = gen_p

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def get_person(self, person_id: UUID) -> Optional[dict]:
        return self.persons.get(person_id)

    def get_gender(self, person_id: UUID) -> Optional[Gender]:
        p = self.persons.get(person_id)
        return p["gender"] if p else None

    def get_generation(self, person_id: UUID) -> Optional[int]:
        return self._generations.get(person_id)

    def get_spouse(self, person_id: UUID) -> Optional[UUID]:
        spouses = self.spouses.get(person_id, [])
        return spouses[0] if spouses else None

    def get_father(self, person_id: UUID) -> Optional[UUID]:
        for parent_id, rtype in self.parents.get(person_id, []):
            if rtype == ParentRelationshipType.BIOLOGICAL and self.get_gender(parent_id) == Gender.MALE:
                return parent_id
        for parent_id, _ in self.parents.get(person_id, []):
            if self.get_gender(parent_id) == Gender.MALE:
                return parent_id
        return None

    def get_mother(self, person_id: UUID) -> Optional[UUID]:
        for parent_id, rtype in self.parents.get(person_id, []):
            if rtype == ParentRelationshipType.BIOLOGICAL and self.get_gender(parent_id) == Gender.FEMALE:
                return parent_id
        for parent_id, _ in self.parents.get(person_id, []):
            if self.get_gender(parent_id) == Gender.FEMALE:
                return parent_id
        return None

    # ------------------------------------------------------------------
    # Graph traversal
    # ------------------------------------------------------------------

    def path_to_root(self, person_id: UUID) -> list[UUID]:
        path: list[UUID] = [person_id]
        visited: set[UUID] = {person_id}
        queue: deque[UUID] = deque([person_id])
        while queue:
            current = queue.popleft()
            for parent_id, _ in self.parents.get(current, []):
                if parent_id not in visited:
                    visited.add(parent_id)
                    path.append(parent_id)
                    queue.append(parent_id)
        return path

    def find_lca(
        self, person_a: UUID, person_b: UUID
    ) -> tuple[Optional[UUID], list[UUID], list[UUID]]:
        if person_a == person_b:
            return person_a, [person_a], [person_b]

        ancestors_a: dict[UUID, int] = {}
        queue: deque[tuple[UUID, int]] = deque([(person_a, 0)])
        visited_a: set[UUID] = {person_a}
        while queue:
            current, dist = queue.popleft()
            ancestors_a[current] = dist
            for parent_id, _ in self.parents.get(current, []):
                if parent_id not in visited_a:
                    visited_a.add(parent_id)
                    queue.append((parent_id, dist + 1))

        queue = deque([(person_b, 0)])
        visited_b: set[UUID] = {person_b}
        while queue:
            current, dist = queue.popleft()
            if current in ancestors_a:
                lca = current
                path_a = self._reconstruct_path(person_a, lca)
                path_b = self._reconstruct_path(person_b, lca)
                return lca, path_a, path_b
            for parent_id, _ in self.parents.get(current, []):
                if parent_id not in visited_b:
                    visited_b.add(parent_id)
                    queue.append((parent_id, dist + 1))
        return None, [], []

    def _reconstruct_path(self, start: UUID, target: UUID) -> list[UUID]:
        if start == target:
            return [start]
        queue: deque[list[UUID]] = deque([[start]])
        visited: set[UUID] = {start}
        while queue:
            path = queue.popleft()
            last = path[-1]
            for parent_id, _ in self.parents.get(last, []):
                if parent_id == target:
                    return path + [parent_id]
                if parent_id not in visited:
                    visited.add(parent_id)
                    queue.append(path + [parent_id])
        return [start]

    def all_descendants(self, person_id: UUID) -> set[UUID]:
        result: set[UUID] = set()
        queue: deque[UUID] = deque([person_id])
        while queue:
            current = queue.popleft()
            for child_id, _ in self.children.get(current, []):
                if child_id not in result:
                    result.add(child_id)
                    queue.append(child_id)
        return result

    def _generation_gap(self, ancestor_id: UUID, descendant_id: UUID) -> int:
        gen_a = self._generations.get(ancestor_id)
        gen_d = self._generations.get(descendant_id)
        if gen_a is not None and gen_d is not None:
            return gen_d - gen_a
        path = self.path_to_root(descendant_id)
        if ancestor_id in path:
            return path.index(ancestor_id)
        return 0

    def _is_elder(self, a_id: UUID, b_id: UUID) -> Optional[bool]:
        """Is a older than b?"""
        a_gen = self._generations.get(a_id)
        b_gen = self._generations.get(b_id)
        if a_gen is not None and b_gen is not None and a_gen != b_gen:
            return a_gen < b_gen

        a_p = self.persons.get(a_id)
        b_p = self.persons.get(b_id)
        if a_p and b_p:
            a_dob = a_p.get("date_of_birth") or a_p.get("birth_year")
            b_dob = b_p.get("date_of_birth") or b_p.get("birth_year")
            if a_dob and b_dob:
                return a_dob < b_dob
        return None

    # ------------------------------------------------------------------
    # Main inference entry point
    # ------------------------------------------------------------------

    def infer(self, from_id: UUID, to_id: UUID) -> RelationshipResult:
        """
        Infer relationship FROM `from_id` TO `to_id`.

        Returns what `to_id` is from `from_id`'s perspective.
        E.g., infer(ramesh_id, amit_id) → "Beta (Son)"
              infer(amit_id, ramesh_id) → "Papa (Father)"
        """
        if from_id == to_id:
            return RelationshipResult("Self", "self", 0, False, None, 0)

        person = self.persons.get(from_id)
        target = self.persons.get(to_id)
        if not person or not target:
            return RelationshipResult("Unknown", "unknown", 0, False, None, 0)

        p_gender = person["gender"]
        t_gender = target["gender"]

        # 1) Direct parent-child
        for child_id, rtype in self.children.get(from_id, []):
            if child_id == to_id:
                return self._parent_to_child(from_id, to_id, rtype)
        for parent_id, rtype in self.parents.get(from_id, []):
            if parent_id == to_id:
                return self._child_to_parent(from_id, to_id, rtype)

        # 2) Spouse
        if to_id in self.spouses.get(from_id, []):
            return self._spouse_result(p_gender, t_gender)

        # 3) Descendant
        desc = self.all_descendants(from_id)
        if to_id in desc:
            return self._ancestor_to_descendant(from_id, to_id)

        # 4) Ancestor
        if to_id in self.path_to_root(from_id):
            return self._descendant_to_ancestor(from_id, to_id)

        # 5) LCA-based (siblings, cousins, aunt/uncle, niece/nephew)
        lca_id, path_a, path_b = self.find_lca(from_id, to_id)
        if lca_id is None:
            via = self._try_via_spouse(from_id, to_id)
            if via:
                return via
            return RelationshipResult("Unknown", "unknown", 0, False, None, 0)

        steps_a = len(path_a) - 1
        steps_b = len(path_b) - 1

        if steps_a == 1 and steps_b == 1:
            return self._sibling(from_id, to_id, lca_id)

        if steps_a >= 2 and steps_b >= 2:
            return self._cousin(from_id, to_id, lca_id, steps_a, steps_b)

        if steps_a == 2 and steps_b == 1:
            return self._parent_sibling(from_id, to_id, lca_id)

        if steps_a == 1 and steps_b == 2:
            return self._sibling_child(from_id, to_id, lca_id)

        via = self._try_via_spouse(from_id, to_id)
        if via:
            return via
        return RelationshipResult("Unknown", "unknown", 0, False, None, 0)

    # ------------------------------------------------------------------
    # Spouse-mediated inference (in-laws)
    # ------------------------------------------------------------------

    def _try_via_spouse(self, from_id: UUID, to_id: UUID) -> Optional[RelationshipResult]:
        spouse_id = self.get_spouse(from_id)
        if not spouse_id:
            return None
        sp = self.persons.get(spouse_id)
        if not sp:
            return None

        result = self.infer(spouse_id, to_id)
        if result.relationship_type == "unknown":
            return None

        mapped = self._remap_in_law(from_id, spouse_id, to_id, result)
        if mapped:
            return mapped
        # Fallback: label as spouse's relation with via_spouse flag
        return RelationshipResult(
            label=f"Spouse's {result.label}",
            relationship_type=result.relationship_type,
            path_length=result.path_length + 1,
            blood_relation=False,
            maternal_side=result.maternal_side,
            generation_difference=result.generation_difference,
            via_spouse=True,
        )

    def _remap_in_law(
        self, from_id: UUID, spouse_id: UUID, to_id: UUID, base: RelationshipResult
    ) -> Optional[RelationshipResult]:
        """Remap a blood relationship through spouse to an in-law term."""
        p_gender = self.get_gender(from_id)
        t_gender = self.get_gender(to_id)

        rt = base.relationship_type

        if rt == "father":
            return self._build("Sasur (Father-in-law)", "father_in_law", 2, False, None, 1)
        if rt == "mother":
            return self._build("Saas (Mother-in-law)", "mother_in_law", 2, False, None, 1)

        if rt == "son":
            return self._build(
                "Damad (Son-in-law)" if t_gender == Gender.MALE else "Bahu (Daughter-in-law)",
                "child_in_law", 2, False, None, -1,
            )
        if rt == "daughter":
            return self._build(
                "Damad (Son-in-law)" if t_gender == Gender.MALE else "Bahu (Daughter-in-law)",
                "child_in_law", 2, False, None, -1,
            )

        if rt == "brother":
            if p_gender == Gender.MALE:
                return self._build("Saala (Brother-in-law)", "brother_in_law", 2, False, None, 0)
            return self._build("Jija (Brother-in-law)", "brother_in_law", 2, False, None, 0)

        if rt == "sister":
            if p_gender == Gender.MALE:
                return self._build("Saali (Sister-in-law)", "sister_in_law", 2, False, None, 0)
            return self._build("Nanad (Sister-in-law)", "sister_in_law", 2, False, None, 0)

        return None

    # ------------------------------------------------------------------
    # Label generators
    # ------------------------------------------------------------------

    def _child_to_parent(
        self, child_id: UUID, parent_id: UUID, rtype: ParentRelationshipType
    ) -> RelationshipResult:
        gen_gap = self._generation_gap(parent_id, child_id)
        p_gender = self.get_gender(parent_id)
        prefix = self._rtype_prefix(rtype)

        maternal = not self._is_on_paternal_side(child_id, parent_id)
        if gen_gap == 1:
            label = f"{prefix}Papa (Father)" if p_gender == Gender.MALE else f"{prefix}Mummy (Mother)"
            rt = "father" if p_gender == Gender.MALE else "mother"
            return self._build(label, rt, 1, True, maternal, gen_gap)
        elif gen_gap == 2:
            if p_gender == Gender.MALE:
                label = f"{prefix}Dada (Paternal Grandfather)" if not maternal else f"{prefix}Nana (Maternal Grandfather)"
                rt = "paternal_grandfather" if not maternal else "maternal_grandfather"
            else:
                label = f"{prefix}Dadi (Paternal Grandmother)" if not maternal else f"{prefix}Nani (Maternal Grandmother)"
                rt = "paternal_grandmother" if not maternal else "maternal_grandmother"
            return self._build(label, rt, 2, True, maternal, gen_gap)
        elif gen_gap == 3:
            if p_gender == Gender.MALE:
                label = f"{prefix}Par-dada (Great Grandfather)" if not maternal else f"{prefix}Par-nana (Great Grandfather)"
            else:
                label = f"{prefix}Par-dadi (Great Grandmother)" if not maternal else f"{prefix}Par-nani (Great Grandmother)"
            return self._build(label, f"{'paternal' if not maternal else 'maternal'}_great_grandparent", 3, True, maternal, gen_gap)
        else:
            return self._build(f"{gen_gap}x Great Grandparent", "ancestor", gen_gap, True, maternal, gen_gap)

    def _parent_to_child(
        self, parent_id: UUID, child_id: UUID, rtype: ParentRelationshipType
    ) -> RelationshipResult:
        c_gender = self.get_gender(child_id)
        prefix = self._rtype_prefix(rtype)
        label = f"{prefix}Beta (Son)" if c_gender == Gender.MALE else f"{prefix}Beti (Daughter)"
        return self._build(label, "son" if c_gender == Gender.MALE else "daughter", 1, True, None, 1)

    def _spouse_result(self, from_gender: Gender, to_gender: Gender) -> RelationshipResult:
        if from_gender == Gender.MALE:
            return self._build("Patni (Wife)", "wife", 1, False, None, 0)
        return self._build("Pati (Husband)", "husband", 1, False, None, 0)

    def _ancestor_to_descendant(self, ancestor_id: UUID, descendant_id: UUID) -> RelationshipResult:
        steps = self._generation_gap(ancestor_id, descendant_id)
        t_gender = self.get_gender(descendant_id)
        if steps == 1:
            label = "Beta (Son)" if t_gender == Gender.MALE else "Beti (Daughter)"
            rt = "son" if t_gender == Gender.MALE else "daughter"
        elif steps == 2:
            label = "Pota (Grandson)" if t_gender == Gender.MALE else "Poti (Granddaughter)"
            rt = "grandson" if t_gender == Gender.MALE else "granddaughter"
        elif steps == 3:
            label = "Par-pota (Great Grandson)" if t_gender == Gender.MALE else "Par-poti (Great Granddaughter)"
            rt = "great_grandson" if t_gender == Gender.MALE else "great_granddaughter"
        else:
            label = f"{steps}x Great Grandson" if t_gender == Gender.MALE else f"{steps}x Great Granddaughter"
            rt = "descendant"
        return self._build(label, rt, steps, True, None, steps)

    def _descendant_to_ancestor(self, descendant_id: UUID, ancestor_id: UUID) -> RelationshipResult:
        steps = self._generation_gap(ancestor_id, descendant_id)
        t_gender = self.get_gender(ancestor_id)
        maternal = not self._is_on_paternal_side(descendant_id, ancestor_id)
        if steps == 1:
            label = "Papa (Father)" if t_gender == Gender.MALE else "Mummy (Mother)"
            rt = "father" if t_gender == Gender.MALE else "mother"
        elif steps == 2:
            if t_gender == Gender.MALE:
                label = "Dada (Paternal Grandfather)" if not maternal else "Nana (Maternal Grandfather)"
                rt = "paternal_grandfather" if not maternal else "maternal_grandfather"
            else:
                label = "Dadi (Paternal Grandmother)" if not maternal else "Nani (Maternal Grandmother)"
                rt = "paternal_grandmother" if not maternal else "maternal_grandmother"
        elif steps == 3:
            if t_gender == Gender.MALE:
                label = "Par-dada (Great Grandfather)" if not maternal else "Par-nana (Great Grandfather)"
            else:
                label = "Par-dadi (Great Grandmother)" if not maternal else "Par-nani (Great Grandmother)"
            rt = "great_grandparent"
        else:
            label = f"{steps}x Great Grandparent"
            rt = "ancestor"
        return self._build(label, rt, steps, True, maternal, -steps)

    def _sibling(self, a_id: UUID, b_id: UUID, lca_id: UUID) -> RelationshipResult:
        t_gender = self.get_gender(b_id)
        elder = self._is_elder(a_id, b_id)
        prefix = "Elder " if elder else "Younger "
        label = f"{prefix}Bhai (Brother)" if t_gender == Gender.MALE else f"{prefix}Behen (Sister)"
        rt = f"{'elder' if elder else 'younger'}_brother" if t_gender == Gender.MALE else f"{'elder' if elder else 'younger'}_sister"
        return self._build(label, rt, 2, True, None, 0)

    def _parent_sibling(self, child_id: UUID, parent_sibling_id: UUID, lca_id: UUID) -> RelationshipResult:
        path_child, _ = self._reconstruct_path(child_id, lca_id), [lca_id]
        if len(path_child) < 2:
            fallback = self._default_uncle_aunt_label(parent_sibling_id)
            return self._build(fallback, "uncle_aunt", 2, True, None, -1)

        parent_id = path_child[1]
        parent_gender = self.get_gender(parent_id)
        sibling_gender = self.get_gender(parent_sibling_id)
        maternal = parent_gender == Gender.FEMALE
        elder = self._is_elder(parent_sibling_id, parent_id)

        if sibling_gender == Gender.MALE:
            if maternal:
                return self._build("Mama (Maternal Uncle)", "maternal_uncle", 2, True, True, -1)
            if elder:
                return self._build("Tau (Paternal Uncle - elder)", "paternal_uncle_elder", 2, True, False, -1)
            return self._build("Chacha (Paternal Uncle - younger)", "paternal_uncle_younger", 2, True, False, -1)
        else:
            if maternal:
                return self._build("Masi (Maternal Aunt)", "maternal_aunt", 2, True, True, -1)
            return self._build("Bua (Paternal Aunt)", "paternal_aunt", 2, True, False, -1)

    def _sibling_child(self, a_id: UUID, b_id: UUID, lca_id: UUID) -> RelationshipResult:
        t_gender = self.get_gender(b_id)
        if t_gender == Gender.MALE:
            return self._build("Bhanja (Nephew)", "nephew", 2, True, None, 1)
        elif t_gender == Gender.FEMALE:
            return self._build("Bhanji (Niece)", "niece", 2, True, None, 1)
        return self._build("Nibling (Niece/Nephew)", "nibling", 2, True, None, 1)

    def _cousin(
        self, a_id: UUID, b_id: UUID, lca_id: UUID, steps_a: int, steps_b: int
    ) -> RelationshipResult:
        cousin_degree = min(steps_a, steps_b) - 1
        removal = abs(steps_a - steps_b)
        t_gender = self.get_gender(b_id)
        base = "Cousin Brother" if t_gender == Gender.MALE else "Cousin Sister"

        path_a, path_b = [lca_id], [lca_id]
        if cousin_degree == 1 and removal == 0:
            label = f"{base} (First Cousin)"
            rt = "first_cousin"
        elif cousin_degree == 1 and removal == 1:
            label = f"{base} (First Cousin Once Removed)"
            rt = "first_cousin_once_removed"
        elif cousin_degree == 2 and removal == 0:
            label = f"{base} (Second Cousin)"
            rt = "second_cousin"
        elif cousin_degree == 2 and removal == 1:
            label = f"{base} (Second Cousin Once Removed)"
            rt = "second_cousin_once_removed"
        else:
            label = f"{base} ({cousin_degree}th Cousin, {removal} Removed)"
            rt = f"{cousin_degree}th_cousin_{removal}_removed"

        return self._build(label, rt, steps_a + steps_b, True, None, steps_b - steps_a)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _build(
        self, label: str, rt: str, path_len: int,
        blood: bool, maternal: Optional[bool], gen_diff: int,
    ) -> RelationshipResult:
        return RelationshipResult(label, rt, path_len, blood, maternal, gen_diff)

    def _rtype_prefix(self, rtype: ParentRelationshipType) -> str:
        mapping = {
            ParentRelationshipType.ADOPTIVE: "(Adoptive) ",
            ParentRelationshipType.STEP: "(Step) ",
            ParentRelationshipType.GUARDIAN: "(Guardian) ",
        }
        return mapping.get(rtype, "")

    def _is_on_paternal_side(self, descendant_id: UUID, ancestor_id: UUID) -> bool:
        return is_paternal_ancestor(descendant_id, ancestor_id, self.parents, self.persons)

    def _default_uncle_aunt_label(self, person_id: UUID) -> str:
        g = self.get_gender(person_id)
        return "Uncle" if g == Gender.MALE else "Aunt"
