# Sprint 16 Bug Report

---

## BUG-001 (CRITICAL) — Default `Visitor` role has no write permissions

**Severity:** Critical  
**Category:** RBAC / Authorization  
**Affects:** All write operations (heritage assets, media, contributions, governance)

**Steps to Reproduce:**
1. Register a new user
2. Login
3. POST `/api/v1/heritage-assets` with valid body

**Expected:** 201 Created

**Actual:** 403 FORBIDDEN — `"Action requires permission grant: 'heritage.create'"`

**Missing permissions on Visitor role:**
- `heritage.create`, `heritage.edit`, `heritage.delete`
- `media.create`, `media.delete`
- `contribution.create`
- `story.create`, `recipe.create`
- All other write operations

**Impact:** All registered users are read-only. No one can contribute content.

**Recommended Fix:** Add default write permissions to the `Visitor` role, or auto-assign a `Contributor`/`Member` role after registration/email verification.

---

## BUG-002 (CRITICAL) — Registered users have no family membership

**Severity:** Critical  
**Category:** Data / Onboarding  
**Affects:** All family-specific operations

**Steps to Reproduce:**
1. Register a new user
2. Login
3. GET `/api/v1/families`

**Expected:** List of families (or option to join/create)

**Actual:** Empty array `[]`

**Root Cause:** Database has 1 family ("Patel Family") and 27 persons, but no user account is linked to any family. The `family_members` table links persons to families, not user accounts.

**Impact:** Users see blank screens across the entire application — no families, no tree, no members, no branches, no events.

**Recommended Fix:** Either:
- Auto-assign users to a family during registration/onboarding
- Link registered user accounts to existing person records in the family
- Provide a family creation or join flow post-registration

---

## BUG-003 (HIGH) — UUID path validation returns 422 instead of 404

**Severity:** High  
**Category:** API Design  
**Affects:** All endpoints with UUID path parameters (heritage-assets, persons, families, etc.)

**Steps to Reproduce:**
```
GET /api/v1/heritage-assets/nonexistent
```

**Expected:** 404 Not Found

**Actual:** 422 Unprocessable Entity — `"Input should be a valid UUID, invalid character: found 'n' at 1"`

**Impact:** Clients cannot distinguish between "resource not found" and "bad input". API consumers must parse error messages.

**Recommended Fix:** Add a custom exception handler for UUID validation errors on path parameters, returning 404 with a "not found" message.

---

## BUG-004 (HIGH) — Rate limiter blocks after 10 requests with 5-minute cooldown

**Severity:** High  
**Category:** Infrastructure / UX  
**Affects:** All authenticated endpoints

**Steps to Reproduce:**
1. Start backend without Redis
2. Make 11+ API calls from the same IP within 60 seconds

**Expected:** Graceful degradation (no Redis in dev)

**Actual:** Hard 429 — `"Rate limit exceeded. Try again in 300 seconds."`

**Impact:** Normal page loads (which trigger multiple API calls) lock users out for 5 minutes during development/demo.

**Recommended Fix:** Either increase the limit (e.g., 60/min), reduce the in-memory cooldown window, or make rate limiting configurable per environment.

---

## BUG-005 (MEDIUM) — Search endpoint allows unauthenticated access

**Severity:** Medium  
**Category:** Security  
**Affects:** POST `/api/v1/search`

**Steps to Reproduce:**
```
POST /api/v1/search
{"q": "test"}
```
(No auth cookie)

**Expected:** 401 Unauthorized

**Actual:** 200, returns search results

**Impact:** Unauthenticated users can search the database. May be intentional but contradicts the auth-required pattern.

**Recommended Fix:** Either add auth requirement or document as public API.

---

## BUG-006 (MEDIUM) — No seed data for heritage assets

**Severity:** Medium  
**Category:** Data  
**Affects:** Heritage asset views

**Steps to Reproduce:**
1. Login
2. GET `/api/v1/heritage-assets`

**Expected:** List of sample heritage assets

**Actual:** Empty array `[]`

**Impact:** No way to test asset browsing, filtering, or search. Creating assets requires elevated permissions (see BUG-001).

**Recommended Fix:** Add heritage asset seed data to `seed_demo_families.py`.
