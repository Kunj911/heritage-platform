# Relationship Intelligence Engine — Architecture & Implementation

## 1. Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    API Layer                             │
│  GET /relationships/{personA}/{personB}                  │
│  GET /families/{id}/tree                                │
│  GET /families/{id}/infer-relationships/{person}        │
│  POST /families/{id}/persons                            │
│  POST /relationships  POST /marriages                   │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│              Validation Layer                            │
│  - person data integrity                                 │
│  - parent-child age gaps, no cycles                     │
│  - no marriage to ancestor/descendant                   │
│  - generation loop detection                            │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│           Relationship Intelligence Engine               │
│                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐  │
│  │  Graph   │  │   LCA    │  │  Indian Kinship Map   │  │
│  │  Builder │──▶│  Finder  │──▶│  Dada/Nana/Tau/Mama  │  │
│  └──────────┘  └──────────┘  │  Bua/Chacha/Masi/... │  │
│                               └──────────────────────┘  │
│  ┌──────────┐  ┌──────────┐                              │
│  │Generation│  │  In-Law  │                              │
│  │Computer  │  │  Remapper│                              │
│  └──────────┘  └──────────┘                              │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│              Cache Layer (Redis)                         │
│  relationship:{family}:{a}:{b} → RelationshipResult     │
│  generation:{family} → dict[person_id, level]           │
│  Invalidated on: person/relationship/marriage mutations  │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│              Database Layer                              │
│  persons (facts only: id, name, gender, dob, dod)       │
│  relationships (parent_id, child_id, type)              │
│  marriages (spouse_1_id, spouse_2_id, status)          │
│  family_branches (organizational, not for inference)    │
│  person_traits (optional: gotra, clan, village, ...)   │
└─────────────────────────────────────────────────────────┘
```

## 2. Graph Traversal Algorithm

### Lowest Common Ancestor (LCA) — Bidirectional BFS

```
find_lca(person_a, person_b):
  1. BFS upward from person_a, recording all ancestors → dict A
  2. BFS upward from person_b, checking each node against dict A
  3. First match = LCA
  4. Reconstruct paths: person_a → LCA and person_b → LCA
```

**Complexity:** O(N) worst case where N = number of persons in tree.
**Optimization:** Use adjacency list indexing (already in place via `parents` dict).

### Generation Computation (Dynamic)

```
compute_generations():
  1. Identify roots (persons with no parent edges)
  2. BFS outward assigning root = 0, children +1, grandchildren +2, etc.
  3. Cached in Redis with family-scoped key
  4. Invalidated when graph structure changes
```

### Paternal/Maternal Side Detection

```
is_paternal_ancestor(descendant, ancestor):
  1. Get path from descendant to root
  2. If ancestor not in path → default to paternal
  3. Get biological father of descendant
  4. If ancestor is in father's path to root → paternal
  5. Otherwise → maternal
```

## 3. Indian Kinship Mapping Specification

### Direct Line (Blood)

| Generations Up | Paternal Male | Paternal Female | Maternal Male | Maternal Female |
|---|---|---|---|---|
| 1 | Papa (Father) | Mummy (Mother) | Papa (Father) | Mummy (Mother) |
| 2 | Dada (Grandfather) | Dadi (Grandmother) | Nana (Grandfather) | Nani (Grandmother) |
| 3 | Par-dada (Great Grandfather) | Par-dadi (Great Grandmother) | Par-nana (Great Grandfather) | Par-nani (Great Grandmother) |

### Direct Line (Descendants)

| Generations Down | Male | Female |
|---|---|---|
| 1 | Beta (Son) | Beti (Daughter) |
| 2 | Pota (Grandson) | Poti (Granddaughter) |
| 3 | Par-pota (Great Grandson) | Par-poti (Great Granddaughter) |

### Siblings

| Context | Male Sibling | Female Sibling |
|---|---|---|
| Elder | Elder Bhai (Brother) | Elder Behen (Sister) |
| Younger | Younger Bhai (Brother) | Younger Behen (Sister) |

### Parent's Siblings

| Side | Uncle (Male) | Aunt (Female) |
|---|---|---|
| Paternal — elder | Tau | Tai |
| Paternal — younger | Chacha | Chachi |
| Paternal — sister | — | Bua (Aunt) |
| Maternal | Mama (Uncle) | Masi (Aunt) |

### In-Law Relationships

| Base Relation | From Male's Perspective | From Female's Perspective |
|---|---|---|
| Spouse's Father | Sasur (Father-in-law) | Sasur (Father-in-law) |
| Spouse's Mother | Saas (Mother-in-law) | Saas (Mother-in-law) |
| Spouse's Brother | Saala (Brother-in-law) | Jija (Brother-in-law) |
| Spouse's Sister | Saali (Sister-in-law) | Nanad (Sister-in-law) |
| Child's Spouse (Male) | Damad (Son-in-law) | Damad (Son-in-law) |
| Child's Spouse (Female) | Bahu (Daughter-in-law) | Bahu (Daughter-in-law) |

### Cousins

| Degree | Removal | Label |
|---|---|---|
| 1st | 0 | First Cousin |
| 1st | 1 | First Cousin Once Removed |
| 2nd | 0 | Second Cousin |
| 2nd | 1 | Second Cousin Once Removed |
| Nth | R | Nth Cousin, R Removed |

## 4. API Design

### Existing (updated)

| Method | Path | Description |
|---|---|---|
| POST | /families/{id}/persons | Create person (no generation/gotra fields) |
| GET | /families/{id}/persons | List persons (with computed generation_level) |
| GET | /persons/{id} | Person detail (with computed generation) |
| PATCH | /persons/{id} | Update person |
| DELETE | /persons/{id} | Delete person |
| POST | /relationships | Create parent-child edge |
| DELETE | /relationships/{id} | Remove parent-child edge |
| POST | /marriages | Create marriage (spouse_1_id/spouse_2_id) |
| PATCH | /marriages/{id} | Update marriage |
| DELETE | /marriages/{id} | Delete marriage |
| GET | /families/{id}/tree | Full family tree (with computed generations) |
| GET | /families/{id}/infer-relationships/{person} | All relationships from person |
| GET | /families/{id}/branches | List family branches |
| POST | /families/{id}/branches | Create family branch |

### New

| Method | Path | Description |
|---|---|---|
| **GET** | **/relationships/{personA}/{personB}** | **Relationship between two specific persons** |

### Response Shape — New Endpoint

```json
GET /relationships/{person_a_id}/{person_b_id}

{
  "relationship": "Mama (Maternal Uncle)",
  "relationship_type": "maternal_uncle",
  "path_length": 2,
  "blood_relation": true,
  "maternal_side": true,
  "generation_difference": -1,
  "via_spouse": false
}
```

## 5. Cache Strategy

### Cache Key Format

| Prefix | Key | Value | TTL | Invalidated When |
|---|---|---|---|---|
| `relationship` | `{family_id}:{personA_id}:{personB_id}` | `RelationshipResult` dict | 1 hour | Any graph mutation in family |
| `generation` | `{family_id}` | `{person_id: level}` dict | 2 hours | Person add/delete or relationship change |

### Invalidation

- **Sweep:** On person create/update/delete, relationship create/delete, marriage create/update/delete — `invalidate_family(family_id)` deletes all keys matching `relationship:{family_id}:*` and the `generation:{family_id}` key.
- **TTL:** All entries self-expire after TTL, so stale data cannot persist indefinitely.

### Miss Path

1. Check Redis → hit → return
2. Check Redis → miss → build engine from DB → compute → store → return

Target: **<100ms** for cached requests, **<500ms** for uncached (100K members).

## 6. Validation Rules

| Rule | Scope | Enforcement |
|---|---|---|
| No self-parent | `ParentRelationship` | Application + FK (same table) |
| Child must be younger | `ParentRelationship` | Application (date/birth_year check) |
| Min 10yr age gap | `ParentRelationship` | Application |
| No duplicate biological parents | `ParentRelationship` | Application (unique check) |
| No circular ancestry | `ParentRelationship` | Application (descendant check) |
| No self-marriage | `Marriage` | Application |
| No marriage to ancestor | `Marriage` | Application (ancestor check) |
| No marriage to descendant | `Marriage` | Application (descendant check) |
| Divorce after marriage | `Marriage` | Application (date check) |
| Min marriage age (15) | `Marriage` | Application |
| No adoption loops | `Marriage` + `ParentRelationship` | Application (graph cycle check) |
| Person not own parent | `ParentRelationship` | Application |
| Living status + no death date | `Person` | Application |
| Death after birth | `Person` | Application |
| No future birth year | `Person` | Application |
| Bulk graph cycle detection | Full graph | `FamilyGraphValidator` |

## 7. Scalability Report

### Target: 100,000+ Members

| Component | Strategy | Expected Performance |
|---|---|---|
| Graph Build | Lazy — built on demand per family. 100K members in one family = 100K nodes, 200K+ edges. Build time ~200ms with adjacency dicts. | <500ms uncached |
| LCA Finder | Bidirectional BFS with ancestor dictionaries. Skips branches that don't lead to target. O(N) worst case. | <50ms avg, <200ms worst |
| Generation Calc | BFS from roots. O(N). Computation cached in Redis at family scope. | <100ms cached, <200ms compute |
| Relationship Inference | Shortest path via LCA + deterministic label mapping. O(path_length). | <5ms per inference |
| Cached Lookup | Redis in-memory. O(1) key lookup if cached. | <5ms |
| Full Family Tree | Load all persons + relationships + marriages in 3 queries. Return with computed generations. Uses `selectinload` to avoid N+1. | <200ms for 100K members |
| Bulk Inference (all relationships from one person) | Run engine.infer() for each other person in the family. Cached individually. | ~1s first time, <10ms cached |
| Concurrent Users | Redis handles cache stamps naturally. Engine is stateless — horizontally scalable. | Linear scale with app instances |

### Bottlenecks

- **Same-family, first-time, all-relationships query:** Building the full engine and running N inferences is O(N²) worst case. Mitigation: lazy per-pair caching warms the cache over time as users browse.
- **Massive single family (1M+ members):** BFS LCA could hit memory limits. Mitigation: paginate tree rendering, limit to immediate sub-trees.

## 8. Implementation Roadmap

### Phase 1 — Schema Migration (1-2 days)
- [x] Create `family_branches` table
- [x] Create `person_traits` table
- [x] Migrate `marriages`: `husband_id/wife_id` → `spouse_1_id/spouse_2_id`
- [x] Drop derivation columns from `persons`
- [x] Update Alembic migration 0014
- [x] Update `__init__.py` model exports

### Phase 2 — Relationship Engine (1-2 days)
- [x] Rewrite `RelationshipEngine` with dynamic generation
- [x] Implement generation calculator (BFS from roots)
- [x] Implement comprehensive Indian kinship mapping (direct, sibling, aunt/uncle, cousin, in-law)
- [x] Implement in-law remapping via spouse mediation
- [x] Cross/parallel cousin support
- [x] Elder/younger sibling via birth dates

### Phase 3 — API & Cache (1 day)
- [x] Create `GET /relationships/{personA}/{personB}` endpoint
- [x] Create Redis `RelationshipCache` service
- [x] Cache relationship lookups with TTL + family-scoped invalidation
- [x] Cache generation levels at family scope
- [x] Wire cache invalidation into all person/relationship/marriage mutations

### Phase 4 — Validation (0.5 day)
- [x] Update `validate_marriage` for `spouse_1_id/spouse_2_id`
- [x] Add marriage-to-ancestor/descendant prevention
- [x] Add `FamilyGraphValidator.bulk_validate()` for cycle detection
- [x] Add adoption loop prevention

### Phase 5 — Frontend Integration (1-2 days)
- [ ] Update `family-tree.ts` API client for new field names
- [ ] Update `FamilyTreeDataDTO` — `generation` → `generation_level`
- [ ] Update `MarriageDTO` — `husbandId`/`wifeId` → `spouse1Id`/`spouse2Id`
- [ ] Update tree page to use computed `generation_level` instead of stored `generation`
- [ ] Add relationship label display to person detail panel
- [ ] Add "Relationship to selected person" indicator on hover
- [ ] Add branch filter UI using `family_branches` endpoint

### Phase 6 — Seed Data Update (0.5 day)
- [ ] Update `seed_demo_families.py` to use `spouse_1_id`/`spouse_2_id`
- [ ] Remove `generation` field from seed persons
- [ ] Add `person_traits` inserts for ancestry metadata

### Phase 7 — Testing & Performance (1 day)
- [ ] Write unit tests for `RelationshipEngine` (all kinship labels)
- [ ] Write integration tests for `/relationships/{a}/{b}` endpoint
- [ ] Write cache invalidation tests
- [ ] Performance benchmark: 10K, 50K, 100K members
- [ ] Verify all 71+ existing checks still pass

## 9. Key Design Decisions

### Why not store `generation` in the DB?
- Generation numbers depend on the full graph structure — adding a root ancestor shifts all numbers.
- Storing them creates migration overhead and potential inconsistency.
- Computing dynamically from roots via BFS is O(N) and trivially cacheable.

### Why `spouse_1_id`/`spouse_2_id` instead of `husband_id`/`wife_id`?
- Inclusive of same-sex marriages where traditional labels don't apply.
- The engine determines spouse-side labels dynamically based on viewer's gender.
- Eliminates gender assumptions at the schema level.

### Why `person_traits` instead of columns for gotra/clan/village?
- These are not used for relationship inference — they're display metadata.
- Key-value storage allows new trait types without schema migrations.
- Keeps the core Person model focused on graph-positioning fields only.

### Why Redis instead of in-memory caching?
- In-memory caching (e.g., `lru_cache`) doesn't survive app restarts and creates cache duplication across multiple app instances.
- Redis provides shared cache across all instances, TTL-based expiration, and atomic invalidation.
- Even without Redis (fallback path), the engine computes from DB directly — just slower.
