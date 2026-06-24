"""
Phase 10 — Comprehensive Implementation Verification Script.

Runs automated checks on:
  1. Relationship engine correctness (Indian family labels)
  2. Validation rules (impossible structures rejected)
  3. Model integrity (Person, Relationship, Marriage fields)
  4. API endpoint existence
  5. Graph traversal correctness (LCA, ancestry, descendants)

Usage: python -m scripts.verify_implementation
"""

import sys
import os
from datetime import date
from uuid import UUID

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Force UTF-8 for Windows console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore

passed = 0
failed = 0
errors: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    global passed, failed
    if condition:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        failed += 1
        msg = f"  [FAIL] {name}"
        if detail:
            msg += f" — {detail}"
        print(msg)
        errors.append(f"{name}: {detail}")


def heading(level: int, title: str) -> None:
    sep = "=" if level == 0 else "-"
    print(f"\n{sep * 60}")
    print(f"  {title}")
    print(sep * 60)


M = lambda s: UUID("00000001-0000-0000-0000-" + "0" * (12 - len(s)) + s)


def build_test_graph():
    from app.services.relationship_engine import RelationshipEngine
    from app.models.family_tree import Gender, ParentRelationshipType

    g = RelationshipEngine()

    def P(pid, fn, gender, **kw):
        g.add_person(pid, fn, "Patel", gender, **kw)

    # Gen 0: Great-grandparents
    P(M("000"), "Chimanlal", Gender.MALE, birth_year=1900)
    P(M("001"), "Jamanben", Gender.FEMALE, birth_year=1902)

    # Gen 1: Grandparents
    P(M("010"), "Mohanlal", Gender.MALE, birth_year=1925)
    P(M("011"), "Shantaben", Gender.FEMALE, birth_year=1928)
    P(M("012"), "Ramanlal", Gender.MALE, birth_year=1920)
    P(M("013"), "Kashmiraben", Gender.FEMALE, birth_year=1923)
    P(M("014"), "Shambhu", Gender.MALE, birth_year=1930)
    P(M("015"), "Shardaben", Gender.FEMALE, birth_year=1933)

    # Gen 2: Parents
    P(M("020"), "Ramesh", Gender.MALE, birth_year=1950)
    P(M("021"), "Sushila", Gender.FEMALE, birth_year=1953)
    P(M("022"), "Manisha", Gender.FEMALE, birth_year=1955)
    P(M("023"), "Rajeshwar", Gender.MALE, birth_year=1952)
    P(M("024"), "Hasmukh", Gender.MALE, birth_year=1948)
    P(M("025"), "Rajni", Gender.FEMALE, birth_year=1951)
    P(M("026"), "Kirit", Gender.MALE, birth_year=1958)
    P(M("027"), "Veena", Gender.FEMALE, birth_year=1961)

    # Gen 3: Self + siblings + cousins
    P(M("030"), "Amit", Gender.MALE, birth_year=1978)
    P(M("031"), "Priya", Gender.FEMALE, birth_year=1980)
    P(M("032"), "Rajesh", Gender.MALE, birth_year=1982)
    P(M("033"), "Neelam", Gender.FEMALE, birth_year=1985)
    P(M("034"), "Sameer", Gender.MALE, birth_year=1984)
    P(M("035"), "Kavita", Gender.FEMALE, birth_year=1987)
    P(M("036"), "Rohan", Gender.MALE, birth_year=1976)
    P(M("037"), "Sneha", Gender.FEMALE, birth_year=1979)
    P(M("038"), "Vikram", Gender.MALE, birth_year=1986)

    # Gen 4: Children
    P(M("040"), "Neha", Gender.FEMALE, birth_year=2005)
    P(M("041"), "Rahul", Gender.MALE, birth_year=2010)

    # Parent-child relationships
    rels = [
        (M("000"), M("010")), (M("001"), M("010")),
        (M("000"), M("012")), (M("001"), M("012")),
        (M("000"), M("014")), (M("001"), M("014")),
        (M("010"), M("020")), (M("011"), M("020")),
        (M("010"), M("022")), (M("011"), M("022")),
        (M("012"), M("024")), (M("013"), M("024")),
        (M("014"), M("026")), (M("015"), M("026")),
        (M("020"), M("030")), (M("021"), M("030")),
        (M("020"), M("032")), (M("021"), M("032")),
        (M("022"), M("034")), (M("023"), M("034")),
        (M("022"), M("035")), (M("023"), M("035")),
        (M("024"), M("036")), (M("025"), M("036")),
        (M("024"), M("037")), (M("025"), M("037")),
        (M("026"), M("038")), (M("027"), M("038")),
        (M("030"), M("040")), (M("031"), M("040")),
        (M("030"), M("041")), (M("031"), M("041")),
    ]
    for p, c in rels:
        g.add_parent_child(p, c, ParentRelationshipType.BIOLOGICAL)

    # Marriages
    mars = [
        (M("000"), M("001")), (M("010"), M("011")), (M("012"), M("013")),
        (M("014"), M("015")), (M("020"), M("021")), (M("022"), M("023")),
        (M("024"), M("025")), (M("026"), M("027")), (M("030"), M("031")),
        (M("032"), M("033")),
    ]
    for a, b in mars:
        g.add_marriage(a, b)

    g.build()
    return g, M


graph, M = build_test_graph()

print("\n  --- Parent-child tests ---")
r = graph.infer(M("030"), M("020"))
check("Son → Father", "Papa" in r.label, r.label)
r = graph.infer(M("020"), M("030"))
check("Father → Son", "Beta" in r.label, r.label)
r = graph.infer(M("040"), M("030"))
check("Daughter → Father", "Papa" in r.label, r.label)
r = graph.infer(M("030"), M("040"))
check("Father → Daughter", "Beti" in r.label, r.label)

print("\n  --- Grandparent tests ---")
r = graph.infer(M("030"), M("010"))
check("Grandson → Paternal Grandfather", "Dada" in r.label, r.label)
r = graph.infer(M("030"), M("011"))
check("Grandson → Paternal Grandmother", "Dadi" in r.label, r.label)
r = graph.infer(M("030"), M("000"))
check("Great Grandson → Great Grandfather", "Great Grandfather" in r.label or "Par-dada" in r.label, r.label)

print("\n  --- Spouse tests ---")
r = graph.infer(M("030"), M("031"))
check("Husband → Wife", "Patni" in r.label, r.label)
r = graph.infer(M("031"), M("030"))
check("Wife → Husband", "Pati" in r.label, r.label)

print("\n  --- Sibling tests ---")
r = graph.infer(M("030"), M("032"))
check("Elder brother → Younger brother", "Bhai" in r.label, r.label)
r = graph.infer(M("032"), M("030"))
check("Younger brother → Elder brother", "Bhai" in r.label, r.label)
r = graph.infer(M("034"), M("035"))
check("Brother → Sister", "Behen" in r.label, r.label)
r = graph.infer(M("020"), M("024"))
check("Cousin (Ramesh→Hasmukh)", "First Cousin" in r.label, r.label)

print("\n  --- First Cousin Once Removed tests ---")
r = graph.infer(M("030"), M("024"))
check("Nephew → Father's cousin (1C1R)", "First Cousin Once Removed" in r.label, r.label)
r = graph.infer(M("030"), M("026"))
check("Nephew → Father's cousin (1C1R)", "First Cousin Once Removed" in r.label, r.label)
r = graph.infer(M("030"), M("022"))
check("Nephew → Bua (Paternal Aunt)", "Bua" in r.label, r.label)
r = graph.infer(M("024"), M("030"))
check("Father's cousin → Nephew (1C1R)", "First Cousin Once Removed" in r.label or "Cousin" in r.label, r.label)
r = graph.infer(M("022"), M("030"))
check("Bua → Bhanja (Nephew)", "Bhanja" in r.label, r.label)

print("\n  --- Second Cousin tests ---")
r = graph.infer(M("030"), M("036"))
check("Second Cousin (Amit→Rohan)", "Second Cousin" in r.label, r.label)
r = graph.infer(M("030"), M("038"))
check("Second Cousin (Amit→Vikram)", "Second Cousin" in r.label, r.label)

print("\n  --- Grandchild tests ---")
r = graph.infer(M("010"), M("041"))
check("Great Grandfather → Great Grandson", "Great Grandson" in r.label or "Grandson" in r.label, r.label)
r = graph.infer(M("020"), M("041"))
check("Grandfather → Grandson", "Grandson" in r.label or "Pota" in r.label, r.label)
r = graph.infer(M("030"), M("041"))
check("Father → Son", "Beta" in r.label, r.label)


# ─── 2. Validation Rules ──────────────────────────────────────────────────
heading(2, "Validation Rules")

from app.validation.family_validator import (
    validate_person_data,
    validate_parent_child_relationship,
    validate_marriage,
    validate_marriage_no_incest,
    validate_no_circular_ancestry,
    ValidationError as ValError,
)
from app.models.family_tree import Gender, ParentRelationshipType, MarriageStatus

# 2a. Person validation
try:
    validate_person_data(Gender.MALE, date_of_birth=date(2000, 1, 1), date_of_death=date(1990, 1, 1))
    check("Death before birth", False, "Should have raised")
except ValError:
    check("Death before birth rejected", True)

try:
    validate_person_data(Gender.MALE, living_status=False)
    check("Deceased without death date", False, "Should have raised")
except ValError:
    check("Deceased without death date rejected", True)

try:
    validate_person_data(Gender.MALE, date_of_birth=date(2000, 1, 1), date_of_death=date(2010, 1, 1))
    check("Valid person data", True)
except ValError as e:
    check("Valid person data", False, str(e))

# 2b. Parent-child validation
try:
    validate_parent_child_relationship(
        UUID("a"*32), UUID("a"*32),
        date(1970, 1, 1), date(1960, 1, 1),
        None, None, Gender.MALE, ParentRelationshipType.BIOLOGICAL,
    )
    check("Self-parent", False, "Should have raised")
except ValError as e:
    check("Self-parent rejected", "SELF_PARENT" in str(e), str(e)[:50])

try:
    validate_parent_child_relationship(
        UUID("b"*32), UUID("c"*32),
        date(1970, 1, 1), date(1960, 1, 1),
        None, None, Gender.MALE, ParentRelationshipType.BIOLOGICAL,
    )
    check("Child older than parent", False, "Should have raised")
except ValError:
    check("Child older than parent rejected", True)

# 2c. Marriage validation
try:
    validate_marriage(
        UUID("a"*32), UUID("a"*32),
        None, None,
    )
    check("Self-marriage", False, "Should have raised")
except ValError:
    check("Self-marriage rejected", True)

try:
    validate_marriage(
        UUID("a"*32), UUID("b"*32),
        date(1990, 1, 1), date(1992, 6, 15),
        marriage_date=date(2010, 1, 1),
    )
    check("Valid marriage", True)
except ValError as e:
    check("Valid marriage", False, str(e))

# 2d. Circular ancestry
try:
    validate_no_circular_ancestry(
        UUID("b"*32), UUID("c"*32),
        {UUID("c"*32)}, set(),
    )
    check("Circular ancestry", False, "Should have raised")
except ValError:
    check("Circular ancestry rejected", True)

try:
    validate_no_circular_ancestry(
        UUID("b"*32), UUID("c"*32),
        set(), set(),
    )
    check("No circular ancestry", True)
except ValError as e:
    check("No circular ancestry", False, str(e))


# ─── 3. Graph Algorithm Correctness ──────────────────────────────────────
heading(3, "Graph Traversal Algorithms")

check("Path to root depth", len(graph.path_to_root(M("041"))) >= 4,
      f"Rahul root path length = {len(graph.path_to_root(M('041')))}")

lca_id, p1, p2 = graph.find_lca(M("030"), M("032"))
check("Siblings share LCA", lca_id is not None, f"LCA = {lca_id}")
check("Siblings LCA is parent", lca_id == M("020"), f"LCA = {lca_id}")

lca_id, p1, p2 = graph.find_lca(M("030"), M("036"))
check("Cousins share LCA", lca_id is not None)
check("Cousins LCA is great-grandparent", lca_id == M("000"), f"LCA = {lca_id}")

desc = graph.all_descendants(M("010"))
check("Grandparent has descendants", len(desc) >= 5, f"{len(desc)} descendants")

check("Grandparent ancestor of grandchild", graph._generation_gap(M("010"), M("030")) > 0,
      "Amit should be descendant of Mohanlal")

sp = graph.get_spouse(M("030"))
check("Spouse lookup", sp == M("031"), f"Spouse of Amit = {sp}")

# In-law via spouse
r = graph.infer(M("031"), M("024"))
check("Spouse → Husband's cousin (in-law)", r.via_spouse, f"label={r.label}")


# ─── 4. Model Schema Integrity ────────────────────────────────────────────
heading(4, "Model Schema Integrity")

from app.models.family_tree import Person, Relationship, Marriage
from app.models.person_trait import PersonTrait
from app.models.family_branch import FamilyBranch

person_fields = {c.name for c in Person.__table__.columns}
rel_fields = {c.name for c in Relationship.__table__.columns}
mar_fields = {c.name for c in Marriage.__table__.columns}

required_person = {"id", "first_name", "gender", "family_id", "living_status"}
required_rel = {"id", "parent_id", "child_id", "relationship_type"}
required_mar = {"id", "spouse_1_id", "spouse_2_id", "status"}

for f in required_person:
    check(f"Person has field: {f}", f in person_fields, f)
for f in required_rel:
    check(f"Relationship has field: {f}", f in rel_fields, f)
for f in required_mar:
    check(f"Marriage has field: {f}", f in mar_fields, f)

removed_person = {"gotra", "native_village", "clan", "surname_lineage", "family_branch", "bloodline", "occupation"}
for f in removed_person:
    check(f"Person no longer has field: {f}", f not in person_fields, f)

# Verify new models exist
check("PersonTrait model exists", PersonTrait.__tablename__ == "person_traits")
check("FamilyBranch model exists", FamilyBranch.__tablename__ == "family_branches")

# Verify person_traits columns
trait_fields = {c.name for c in PersonTrait.__table__.columns}
for f in {"id", "person_id", "trait_type", "trait_value"}:
    check(f"PersonTrait has field: {f}", f in trait_fields, f)

branch_fields = {c.name for c in FamilyBranch.__table__.columns}
for f in {"id", "family_id", "branch_name"}:
    check(f"FamilyBranch has field: {f}", f in branch_fields, f)


# ─── 5. API Endpoint Existence ────────────────────────────────────────────
heading(5, "API Endpoint Registration")

from app.main import app

existing_routes = {route.path for route in app.routes}
expected_endpoints = [
    "/api/v1/families/{family_id}/persons",
    "/api/v1/persons/{person_id}",
    "/api/v1/relationships",
    "/api/v1/marriages",
    "/api/v1/families/{family_id}/tree",
    "/api/v1/families/{family_id}/branches",
    "/api/v1/families/{family_id}/infer-relationships/{person_id}",
    "/api/v1/relationships/{person_a_id}/{person_b_id}",
]
for ep in expected_endpoints:
    found = any(ep.rstrip("/") in r for r in existing_routes) or ep in existing_routes
    check(f"API route registered: {ep}", found, f"Not found among {len(existing_routes)} routes")


# ─── Summary ──────────────────────────────────────────────────────────────
heading(0, "VERIFICATION SUMMARY")
total = passed + failed
print(f"  Total checks: {total}")
print(f"  Passed:       {passed}")
print(f"  Failed:       {failed}")
print(f"  Pass rate:    {passed/total*100:.1f}%" if total > 0 else "  No checks run")

if failed > 0:
    print(f"\n  Errors:")
    for e in errors:
        print(f"    {e}")

print()
sys.exit(0 if failed == 0 else 1)
