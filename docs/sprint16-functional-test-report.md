# Sprint 16 — End-to-End Functional Testing Report

**Environment:** Backend `http://localhost:8002`, Frontend `http://localhost:3000`  
**Test User:** `test@test.com` (Role: `Visitor`)  
**Database:** SQLite (`local.db`) — 1 Family, 27 Persons, 0 Heritage Assets, 3 Branches  
**Date:** 2026-06-24  
**Test Method:** Automated API-level tests (httpx) + frontend smoke tests

## Summary

| Category | Tests | Pass | Fail | Pass Rate |
|---|---|---|---|---|
| Authentication | 22 | 22 | 0 | **100%** |
| Heritage Assets | 12 | 2 | 10 | **17%** |
| Collections/Albums | 6 | 0 | 6 | **0%** |
| Search | 4 | 3 | 1 | **75%** |
| Media Management | 4 | 1 | 3 | **25%** |
| Family/Persons | 10 | 0 | 10 | **0%** |
| Error Handling | 3 | 3 | 0 | **100%** |
| **Total** | **61** | **31** | **30** | **51%** |

## Detailed Results

### AUTHENTICATION (22/22 PASS)

| ID | Test | Result |
|---|---|---|
| A1 | Login with valid credentials | ✅ 200, sets cookies |
| A2 | Login with wrong password | ✅ 401 |
| A3 | Login with unknown email | ✅ 401 (generic message) |
| A4 | Login with empty body | ✅ 422 |
| A5 | Login with missing password | ✅ 422 |
| A6 | Register with valid data | ✅ 201 |
| A7 | Register with duplicate email | ✅ 409 |
| A8 | Register with empty body | ✅ 422 |
| A9 | Register with invalid data | ✅ 422, field-level errors |
| A10 | GET /me authenticated | ✅ 200, email/roles/permissions |
| A11 | GET /me unauthenticated | ✅ 401 |
| A12 | GET /me after logout | ✅ 401 |
| A13 | Token refresh | ✅ 200, new tokens issued |
| A14 | Token refresh without cookie | ✅ 401 |
| A15 | Refresh status | ✅ 200 |
| A16 | Logout | ✅ 200, session cleared |
| A17 | Anon → admin dashboard | ✅ 401 |
| A18 | Visitor → admin dashboard | ✅ 403 |
| A19 | Visitor → analytics | ✅ 403 |
| A20 | Visitor → audit log | ✅ 403 |
| A21 | Visitor → moderation queue | ✅ 403 |
| A22 | Visitor → admin users | ✅ 403 |

### HERITAGE ASSETS (2/12 PASS)

| ID | Test | Result | Notes |
|---|---|---|---|
| H1 | List assets | ✅ 200 | Empty array (no data) |
| H2 | Create asset | ❌ 403 | Visitor lacks `heritage.create` |
| H3 | Get asset by ID | ✅ 200 | |
| H4 | Edit asset | ❌ 403 | Needs `heritage.edit` |
| H5 | Delete asset | ❌ 403 | Needs `heritage.delete` |
| H6 | Get non-existent | ❌ 422 | Should be 404 |
| H7 | Edit non-existent | ❌ 422 | Should be 404 |
| H8 | Delete non-existent | ❌ 422 | Should be 404 |
| H9 | Create empty body | ❌ 403 | Permission check before validation |
| H10 | XSS in title | ❌ 403 | Permission denied |
| H11 | Unicode in title | ❌ 403 | Permission denied |
| H12 | Long title | ❌ 403 | Permission denied |

### SEARCH (3/4 PASS)

| ID | Test | Result | Notes |
|---|---|---|---|
| S1 | Full text search | ✅ 200 | |
| S2 | Empty query | ✅ 200 | |
| S3 | Autocomplete | ✅ 200 | |
| S4 | Anon search | ❌ 200 | Public, no auth required |

### MEDIA MANAGEMENT (1/4 PASS)

| ID | Test | Result |
|---|---|---|
| M1 | Request upload URL | ❌ 403 — needs `media.create` |
| M2 | Get media | ✅ 200 |
| M3 | Download URL | ❌ Blocked by M1 |
| M4 | Delete media | ❌ Blocked by M1 |

### ERROR HANDLING (3/3 PASS)

| ID | Test | Result |
|---|---|---|
| E1 | SQL injection attempt | ✅ 401/422 |
| E2 | Anon access to protected resources | ✅ 401 |
| E3 | Method not allowed | ✅ 405 |
