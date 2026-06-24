# Sprint 16.5 – Phase 1: Architecture Analysis Report

## 1. Current Architecture Overview

### Technology Stack
- **Frontend**: Next.js 14 (App Router), Zustand, TanStack Query, Tailwind CSS, React Flow
- **Backend**: FastAPI (Python), SQLAlchemy async, Alembic migrations
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **Auth**: JWT tokens (access + refresh), HttpOnly cookies, Argon2 password hashing
- **Rate Limiter**: Redis-backed, falls back to in-memory with 10 req/min default

### Database Schema (103 tables)
Major entities: `users`, `roles`, `permissions`, `families`, `persons`, `family_members`, `relationships`, `marriages`, `family_branches`, `heritage_assets`, `media_assets`, `contributions`, `notifications`, `events`, `governance` (constitution, council, preservation), `analytics`, etc.

---

## 2. Current Flows

### A) Onboarding Flow (Post-Registration)

```
Register (/api/v1/auth/register)
  → Creates User (status=active, email_verified=False)
  → Assigns Role: Visitor
  → No Person record created
  → No email verification sent (no SMTP wired)
  → Returns user object (201)

Login (/api/v1/auth/login)
  → Checks email_verified==True → REJECTS (blocked)
  → [MANUAL FIX REQUIRED: set email_verified=True in DB]
  → Sets access_token + refresh_token cookies

Post-Login
  → GET /api/v1/families → [] empty
    (only returns families where user is `created_by`)
  → User sees blank screen
```

**Gaps:**
- No email verification endpoint exists
- No post-registration onboarding wizard
- No family creation option (requires `heritage.create` which Visitor lacks)
- No family join mechanism
- No Person record created for user
- No user-to-family linking

### B) User Creation Flow

```
POST /api/v1/auth/register
  Body: { email, password, first_name, last_name }
  → Validates password (min 12 chars, upper, lower, digit, special)
  → Checks email uniqueness
  → Creates User with:
    - id = uuid4
    - status = "active"
    - email_verified = False
    - roles = [Visitor]
  → Returns User (no tokens, not logged in)
```

**Gaps:**
- `email_verified` defaults to False with no way to set it
- Visitor role has no write permissions (BUG-001)
- No Person record created for the User
- No family membership created

### C) Family Creation Flow

```
POST /api/v1/families
  Requires: heritage.create permission
  Body: { name, origin_culture?, primary_language?, etc. }
  → Creates Family with created_by = current_user.id
  → Returns Family

GET /api/v1/families
  → Repository filters: Family.created_by == user_id
  → Only returns families the user CREATED, not joined
```

**Gaps:**
- Visitor cannot create families (lacks `heritage.create`)
- No way to "join" a family
- No invitation system
- No person created for the user when creating a family

### D) Family Member Relationship Model (DUAL SYSTEM)

```
SYSTEM 1: FamilyMember (table: family_members)
  - Used for: content attribution (stories, recipes, migrations)
  - Fields: id, family_id, user_id, first_name, last_name, relationship_type (head/spouse/child), birth_year, death_year, biography, photo_url, generation, parent_id
  - Linked to: Family (via family_id), User (via user_id)
  - Self-referential: parent_id → FamilyMember.id (for hierarchy)

SYSTEM 2: Person (table: persons)
  - Used for: family tree, relationship inference engine
  - Fields: id, family_id, user_id, first_name, middle_name, last_name, gender, dates, living_status, biography, photo_url
  - Linked to: Family (via family_id), User (via user_id)
  - Relationships stored separately:
    - relationships table (parent_id → child_id, type: biological/adoptive/step/guardian)
    - marriages table (spouse_1_id → spouse_2_id, status: active/divorced/separated/widowed)
```

**Critical Gap:** FamilyMember and Person are UNRELATED. There is no link between them. Content attribution uses FamilyMember, but the tree uses Person. Both have `user_id` fields that are rarely populated.

### E) Role Assignment Process

Roles are seeded in `seed_demo_families.py`:

| Role | Permissions | Default? |
|------|------------|----------|
| Guest | heritage.read, media.read | No |
| **Visitor** | + user.read, user.update | **YES (default on register)** |
| Contributor | + contribution.create/read/update, media.create/update | No |
| Researcher | + heritage.create | No |
| Moderator | + contribution.delete, media.delete | No |
| SiteAdmin | + heritage.update, heritage.delete | No |
| PlatformAdmin | + user.create/update/delete, admin.access | No |
| SuperAdmin | Same as PlatformAdmin | No |

**Critical Gap:** The Visitor role (assigned on registration) has NO write permissions. Users cannot create families, heritage assets, media, contributions, stories, or anything else.

---

## 3. Database Relationship Diagram (Text)

```
users ──< user_roles >── roles ──< role_permissions >── permissions
  │                              │
  │                              └── parent_role_id (self-ref)
  │
  ├──< family_members (user_id)
  │     │
  │     ├──> families (family_id)
  │     └── parent_id (self-ref)
  │
  ├──< persons (user_id)
  │     │
  │     ├──> families (family_id)
  │     ├──< relationships (parent_id)
  │     ├──< relationships (child_id)
  │     ├──< marriages (spouse_1_id)
  │     ├──< marriages (spouse_2_id)
  │     └──< person_traits
  │
  ├──< refresh_tokens
  │
  └──> families (created_by)

families ──< branches ──< members, media, documents, achievements, timeline, migrations, scores
```

---

## 4. Places Impacted by Changes

### Backend (Phases 2-6, 9-10)

| File | Impact |
|------|--------|
| `app/models/auth.py` | Add `linked_person_id`, `verification_status`, `joined_family_at` to User |
| `app/models/family.py` | Add member lifecycle states, audit fields |
| `app/models/family_tree.py` | Person ↔ User linking |
| `app/services/auth.py` | Registration: auto-link Person, send to onboarding |
| `app/services/family.py` | Family creation with root member, join requests, approvals |
| `app/services/authorization.py` | New roles (FamilyMember, FamilyAdmin), family-scoped permissions |
| `app/api/v1/auth.py` | New onboarding endpoints |
| `app/api/v1/family.py` | New member approval, join request endpoints |
| `app/core/security.py` | UUID validation → 404 fix |
| `app/core/rate_limiter.py` | Configurable limits |
| `app/services/relationship_engine.py` | Dynamic relationship resolver (Phase 7) |
| `migrations/` | New migration for User fields |

### Frontend (Phases 4-8, 11, 13)

| File | Impact |
|------|--------|
| `app/register/page.tsx` | Redirect to onboarding instead of login |
| New: `app/onboarding/` | Create/Join family choice |
| New: `app/onboarding/create-family/` | Create family form |
| New: `app/onboarding/join-family/` | Join family with relationship picker |
| `app/family/members/` | Add member with pending state |
| `stores/auth.ts` | Track onboarding state |
| `stores/family.ts` | New join request, approval flows |
| `app/family/tree/` | Redesign with React Flow (Phase 8) |
| `components/members/` | Approval queue UI |
| `services/family.ts` | New API endpoints |
| `types/index.ts` | New types for governance states |

---

## 5. Summary of Critical Gaps

| # | Gap | Phases |
|---|-----|--------|
| 1 | No family governance lifecycle (Pending/Verified/Rejected/Archived) | Phase 2 |
| 2 | No audit logging for member operations | Phase 2 |
| 3 | No User ↔ Person linking | Phase 3 |
| 4 | No post-registration onboarding flow | Phase 4 |
| 5 | No family join/invitation system | Phase 4 |
| 6 | Members added directly to DB without approval | Phase 5, 6 |
| 7 | No approval engine for member additions | Phase 6 |
| 8 | Relationship labels not dynamic per viewer | Phase 7 |
| 9 | Family tree is list-based, not visual | Phase 8 |
| 10 | Visitor role lacks all write permissions | Phase 9 |
| 11 | UUID validation returns 422 instead of 404 | Phase 10 |
| 12 | Rate limiter too aggressive | Phase 10 |
| 13 | No heritage asset seed data | Phase 10, 12 |
| 14 | Collections/Albums not functional | Phase 11 |
| 15 | Only 1 family, 27 persons in seed data | Phase 12 |
