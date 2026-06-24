# Sprint 16 Regression Checklist

## Authentication
- [ ] User can register with valid credentials (201)
- [ ] Registration rejects invalid/missing fields (422)
- [ ] Email verification is required before login
- [ ] User can login with verified credentials (200, cookies set)
- [ ] Login with bad password returns 401, generic message
- [ ] Login with unknown email returns 401, generic message
- [ ] GET /me returns current user profile (200)
- [ ] GET /me without auth returns 401
- [ ] Token refresh works, issues new access+refresh tokens (200)
- [ ] Token refresh without valid cookie returns 401
- [ ] Refresh status returns user info (200)
- [ ] Logout invalidates session (200)
- [ ] Authenticated requests after logout return 401
- [ ] Admin endpoints return 403 for non-admin users
- [ ] Moderation endpoints return 403 for non-moderator users
- [ ] Unauthenticated access returns 401

## Heritage Assets
- [ ] List heritage assets (200, array)
- [ ] Create asset with valid data (201)
- [ ] Create asset with missing fields (422)
- [ ] Create asset with empty body (422)
- [ ] Get asset by ID (200)
- [ ] Edit asset (200)
- [ ] Delete asset (200/204)
- [ ] Get deleted asset (404)
- [ ] Get non-existent asset returns 404 (not 422)
- [ ] Edit non-existent asset returns 404
- [ ] Delete non-existent asset returns 404
- [ ] Unauthenticated asset access returns 401
- [ ] Unauthorized asset operations return 403
- [ ] XSS/special characters in title handled safely
- [ ] Unicode titles supported
- [ ] Very long strings handled without crash

## Collections / Albums
- [ ] List albums (200)
- [ ] Create album with valid data (201)
- [ ] Create album with invalid data (422)
- [ ] Get album by ID (200)
- [ ] Update album (200)
- [ ] Delete album (200/204)

## Media Management
- [ ] Request upload URL returns media_id + upload_url (200)
- [ ] Get media asset (200)
- [ ] Get download URL (200)
- [ ] Delete media (200/204)
- [ ] Unauthenticated media access returns 401
- [ ] Unauthorized media operations return 403

## Search
- [ ] Full text search returns 200 with results
- [ ] Empty query handled gracefully
- [ ] Autocomplete returns suggestions (200)
- [ ] Geo search returns 200
- [ ] Related content returns 200

## Family / Persons
- [ ] List families returns user's families (200)
- [ ] Get family by ID (200)
- [ ] List family members (200)
- [ ] Add family member (201)
- [ ] Get family tree (200)
- [ ] List persons (200)
- [ ] Get person by ID (200)
- [ ] Create person with valid data (201)
- [ ] Create person with missing fields (422)
- [ ] Edit person (200)
- [ ] Delete person (200/204)
- [ ] List branches (200)
- [ ] Get branch detail (200)
- [ ] Get timeline (200)
- [ ] Get feed (200)
- [ ] List stories (200)
- [ ] List recipes (200)
- [ ] List events (200)
- [ ] List traditions (200)
- [ ] List calendar entries (200)

## Error Handling
- [ ] Invalid JSON body returns 422
- [ ] Missing required fields returns 422 with field-level details
- [ ] SQL injection attempts blocked (401/422)
- [ ] XSS in inputs handled safely
- [ ] Unicode characters supported
- [ ] Method not allowed returns 405
- [ ] Extremely long inputs handled without crash
- [ ] Rate limiting returns 429 with Retry-After header
- [ ] Empty query parameters handled gracefully
- [ ] Invalid enum values return 422

## Known Issues to Watch
- [ ] BUG-001: Visitor role needs write permissions
- [ ] BUG-002: Users need family membership on registration
- [ ] BUG-003: UUID path params should return 404 not 422
- [ ] BUG-004: Rate limiter too aggressive for dev
- [ ] BUG-005: Search is public (intentional?)
- [ ] BUG-006: No heritage asset seed data
