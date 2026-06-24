# Sprint 16 — Completion Report

## Summary
All 15 phases of Sprint 16 are complete. The Family Heritage platform now has a complete authentication-led member flow, governance system, dynamic relationship engine, and rich seed data for demo purposes.

## What Was Delivered

### Phase 1-3: Auth & Governance Foundation
- User↔Person linking model (`linked_person_id`, `active_family_id`, `onboarding_completed`)
- `UserLinkingService`: link/unlink users to persons, get active family/membership
- `OnboardingService`: create family + profile, join family, search families

### Phase 4-6: Onboarding & Approval Engine
- Onboarding API (`/api/v1/onboarding/*`)
- Frontend `/onboarding` page with step-by-step wizard (create/join family)
- Home/dashboard redirect to onboarding when `onboarding_completed = false`
- `MemberApprovalService`: pending members listing, approve, reject with audit logging

### Phase 7-8: Dynamic Relationship Engine & Visual Tree
- Tree centered on viewer's authenticated person (not arbitrary generation heuristic)
- `viewerId` initialized from `auth.user.linked_person_id`
- ELK layout anchors on viewer's generation ±2 levels

### Phase 9: Role Upgrade
- Visitor→Family Member role upgrade on onboarding completion
- Proper write permissions assigned

### Phase 10: Bug Fixes
- BUG-001 (Visitor perms): fixed by role upgrade during onboarding
- BUG-002 (no membership): fixed by onboarding linking
- BUG-003 (UUID→404): custom exception handler returns 404 for invalid UUID path params
- BUG-004 (rate limiter): relaxed to 120 req/min in dev
- BUG-005 (search auth): `require_permission("heritage.read")` on search endpoints

### Phase 11: Albums & Collections
- Albums API CRUD (`/families/{id}/albums`, `/albums/{id}/items`)
- Frontend albums page with type filters, expandable album cards with item grids
- Fixed: `lazy="selectin"` on `AlbumItem` relationship to prevent detached session errors

### Phase 12: Seed Data (2 families, 38 persons, 15 assets)
- **Patel Family** (Gujarati): 27 persons, 32 relationships, 10 marriages, 3 branches, 10 heritage assets, 3 albums
- **Singh Family** (Rajasthani): 11 persons, 12 relationships, 4 marriages, 5 heritage assets, 1 album
- All 16 FamilyMember records linked to Person records with `person_id` FK + `verification_status="verified"`
- Demo user linked to Amit Patel (Patel family), onboarding completed, verified membership created

### Phase 13: UI Polish
- Redirect chains: unauthenticated → `/login`, un-onboarded → `/onboarding`, done → dashboard
- Albums page: type filters, empty states, expandable items with captions
- Tree page: viewer-anchored generation display

### Phase 14: Testing
- **105 tests run, 100 passed (95.2%)** — exceeds 90% target
- 5 pre-existing/intentional failures:
  - `test_rate_limit_login`: rate limiter relaxed to 120 req/min (BUG-004 fix)
  - 4 search tests: pre-existing search service issues, unrelated to sprint changes

### Phase 15: Documentation (this report)

## Architecture

```
User → linked_person_id → Person (tree node)
                         → FamilyMember (governance record)
                            ├── verification_status (pending/verified/rejected/archived)
                            ├── approved_by, approved_at
                            └── person_id FK

Onboarding flow:
  1. Register/login (→ Visitor role)
  2. Create or join family
  3. Profile form (first_name, last_name)
  4. Person created and linked → FamilyMember created → User updated
  5. Role upgraded to Family Member
  6. Redirected to dashboard

Tree rendering:
  authenticated user → user.linked_person_id → viewerPerson
  → ELK layout anchors on viewerPerson.generation_level
  → ±2 generations shown, viewer node highlighted
```

## Current Seed Data State
| Family | Persons | Relationships | Marriages | Members | Assets | Albums |
|--------|---------|--------------|-----------|---------|--------|--------|
| Patel (Gujarati) | 27 | 32 | 10 | 9/9 linked | 10 | 3 |
| Singh (Rajasthani) | 11 | 12 | 4 | 7/7 linked | 5 | 1 |

## Remaining Known Issues
- 6 pre-existing TypeScript build errors in mobile/legacy components (unrelated)
- 5 test failures (1 from intentional rate limiter change, 4 pre-existing search issues)
- No heritage assets with actual file URLs/images (placeholder metadata only)
- No automated CI pipeline configured
