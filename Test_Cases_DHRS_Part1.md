# Test Cases Document — DHRS
## Part 1 of 3: Authentication · Facility Registry · Facility Finder · Patient

**Version:** 1.0 | **Date:** 2026-06-29 | **Parent:** Test Strategy and Plan v1.0

---

## Test Case Template

Each test case follows this structure:

| Field | Description |
|-------|-------------|
| **TC-ID** | Unique identifier |
| **Title** | One-line description |
| **Module** | System module |
| **Type** | Functional / Security / Performance / Accessibility |
| **Priority** | P1 (must pass) / P2 (should pass) / P3 (nice to pass) |
| **SRS Ref** | Tracing to SRS requirement |
| **Preconditions** | State required before test execution |
| **Test Data** | Specific data inputs |
| **Steps** | Numbered execution steps |
| **Expected Result** | What must happen |
| **Pass Criteria** | Verifiable assertion |
| **Notes** | Automation hint / edge case notes |

---

## MODULE 1: AUTHENTICATION

---

### TC-AUTH-001
| Field | Detail |
|-------|--------|
| **Title** | Registered active user requests OTP successfully |
| **Module** | Authentication |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-01 |
| **Preconditions** | User with mobile `9000000002` exists in `dhrs_user` table with `is_active = true`; Redis is running; SMS stub is configured |
| **Test Data** | Mobile: `9000000002` |
| **Steps** | 1. Send `POST /api/v1/auth/otp/request/` with body `{"mobile": "9000000002"}` <br> 2. Check HTTP response status <br> 3. Check Redis for key `otp:val:<sha256_of_9000000002>` <br> 4. Check `SMSLog` table for a new entry |
| **Expected Result** | HTTP 200; OTP stored in Redis with 300s TTL; SMS dispatched |
| **Pass Criteria** | Status 200; `"otp_sent": true` in response; Redis key exists with TTL ≤ 300s; SMSLog count +1 |
| **Notes** | In DEV/TEST, OTP is `999999` (bypass); verify Redis key using `redis-cli GET otp:val:<hash>` |

---

### TC-AUTH-002
| Field | Detail |
|-------|--------|
| **Title** | Unregistered mobile number returns same response as registered (no enumeration) |
| **Module** | Authentication |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-01, SRS-NFR-SEC03 |
| **Preconditions** | Mobile `9999999999` does NOT exist in `dhrs_user` |
| **Test Data** | Mobile: `9999999999` |
| **Steps** | 1. Send `POST /api/v1/auth/otp/request/` with `{"mobile": "9999999999"}` <br> 2. Check HTTP status <br> 3. Compare response body with TC-AUTH-001 response body <br> 4. Query `SMSLog` — count entries for this mobile hash |
| **Expected Result** | HTTP 200 with identical response body; no SMS sent; no Redis key created |
| **Pass Criteria** | Status 200; `"otp_sent": true`; SMSLog count unchanged; Redis key absent |
| **Notes** | This prevents attackers from discovering registered mobile numbers |

---

### TC-AUTH-003
| Field | Detail |
|-------|--------|
| **Title** | Inactive user cannot obtain OTP |
| **Module** | Authentication |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-01 |
| **Preconditions** | User with mobile `9000000099` exists with `is_active = false` |
| **Test Data** | Mobile: `9000000099` |
| **Steps** | 1. Send `POST /api/v1/auth/otp/request/` with `{"mobile": "9000000099"}` <br> 2. Check Redis for OTP key <br> 3. Check SMSLog |
| **Expected Result** | HTTP 200 (no enumeration); no OTP in Redis; no SMS sent |
| **Pass Criteria** | Status 200; Redis OTP key absent; SMSLog count unchanged |

---

### TC-AUTH-004
| Field | Detail |
|-------|--------|
| **Title** | Successful OTP verification creates authenticated session |
| **Module** | Authentication |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-02, SRS-AUTH-03 |
| **Preconditions** | OTP requested for `9000000002`; DEV bypass OTP `999999` active |
| **Test Data** | Mobile: `9000000002`; OTP: `999999` |
| **Steps** | 1. `POST /api/v1/auth/otp/request/` — request OTP <br> 2. `POST /api/v1/auth/otp/verify/` with `{"mobile": "9000000002", "otp": "999999"}` <br> 3. Inspect response body <br> 4. Inspect `Set-Cookie` response header <br> 5. Check `dhrs_user.last_login_at` in DB <br> 6. Check Redis for session key |
| **Expected Result** | HTTP 200; user data returned; session cookie set; `last_login_at` updated |
| **Pass Criteria** | Status 200; response contains `user_id`, `role: "MO"`, `facility_name: "PHC Nalgonda"`; `Set-Cookie` contains `HttpOnly`, `Secure`, `SameSite=Strict`; Redis session key exists with TTL ≤ 1800s |

---

### TC-AUTH-005
| Field | Detail |
|-------|--------|
| **Title** | Wrong OTP decrements attempts and shows remaining count |
| **Module** | Authentication |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-04 |
| **Preconditions** | OTP requested for `9000000002` |
| **Test Data** | Mobile: `9000000002`; Wrong OTP: `000000` |
| **Steps** | 1. Request OTP <br> 2. `POST /api/v1/auth/otp/verify/` with wrong OTP `000000` <br> 3. Check error code and message <br> 4. Repeat with `000001` <br> 5. Check error message for remaining attempts |
| **Expected Result** | HTTP 401 on wrong OTP; message shows remaining attempts; attempts counter in Redis incremented |
| **Pass Criteria** | First wrong: `"2 attempt(s) remaining"`; second wrong: `"1 attempt(s) remaining"` |

---

### TC-AUTH-006
| Field | Detail |
|-------|--------|
| **Title** | Third wrong OTP attempt locks the OTP |
| **Module** | Authentication |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-04 |
| **Preconditions** | OTP requested for `9000000002` |
| **Test Data** | Wrong OTP: `000000` (×3) |
| **Steps** | 1. Request OTP <br> 2. Submit wrong OTP three times <br> 3. Check error on 3rd attempt <br> 4. Submit correct OTP (`999999`) <br> 5. Verify login still fails (OTP deleted after lockout) |
| **Expected Result** | 3rd attempt returns `OTP_LOCKED`; Redis OTP key deleted; correct OTP also fails |
| **Pass Criteria** | 3rd wrong attempt: HTTP 401, error code `OTP_LOCKED`; subsequent correct OTP: HTTP 401, `OTP_EXPIRED` (key gone) |

---

### TC-AUTH-007
| Field | Detail |
|-------|--------|
| **Title** | Expired OTP cannot be used |
| **Module** | Authentication |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-04 |
| **Preconditions** | OTP requested; Redis TTL manually set to 1s for test |
| **Test Data** | Mobile: `9000000002`; OTP: `999999` |
| **Steps** | 1. Request OTP <br> 2. Set Redis TTL for OTP key to 1 second: `redis-cli EXPIRE otp:val:<hash> 1` <br> 3. Wait 2 seconds <br> 4. `POST /api/v1/auth/otp/verify/` with correct OTP |
| **Expected Result** | HTTP 401; error code `OTP_EXPIRED` |
| **Pass Criteria** | Status 401; `"code": "OTP_EXPIRED"` |

---

### TC-AUTH-008
| Field | Detail |
|-------|--------|
| **Title** | OTP rate limit blocks after 5 requests per hour |
| **Module** | Authentication |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-05 |
| **Preconditions** | Redis rate key `otp:rate:<hash_of_9000000002>` cleared; user active |
| **Test Data** | Mobile: `9000000002` |
| **Steps** | 1. Send OTP request 5 times (all should succeed) <br> 2. Send OTP request 6th time <br> 3. Check response |
| **Expected Result** | First 5: HTTP 200; 6th: HTTP 429 |
| **Pass Criteria** | 6th attempt: status 429; error code `OTP_RATE_LIMIT` |
| **Notes** | Clear rate key before test: `redis-cli DEL otp:rate:<hash>` |

---

### TC-AUTH-009
| Field | Detail |
|-------|--------|
| **Title** | Session expires after 30 minutes of inactivity |
| **Module** | Authentication |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC05 |
| **Preconditions** | Logged-in session exists; test config sets `SESSION_COOKIE_AGE = 5` (5 seconds for test) |
| **Test Data** | Any authenticated user |
| **Steps** | 1. Login successfully; note session cookie <br> 2. Wait 6 seconds (past test TTL) <br> 3. `GET /dashboard/` with old session cookie |
| **Expected Result** | Redirect to `/login/?next=/dashboard/` |
| **Pass Criteria** | HTTP 302; redirect to login page |

---

### TC-AUTH-010
| Field | Detail |
|-------|--------|
| **Title** | Logout invalidates session; old cookie cannot be reused |
| **Module** | Authentication |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-06 |
| **Steps** | 1. Login; record session cookie value <br> 2. `POST /api/v1/auth/logout/` <br> 3. Assert redirect to login page <br> 4. `GET /dashboard/` with the same session cookie <br> 5. Assert redirect to login |
| **Expected Result** | Session invalidated; cookie cannot be replayed |
| **Pass Criteria** | Step 2: HTTP 302 to `/login/`; Step 4: HTTP 302 to `/login/` |

---

### TC-AUTH-011
| Field | Detail |
|-------|--------|
| **Title** | Non-digit mobile number rejected at input validation |
| **Module** | Authentication |
| **Type** | Functional |
| **Priority** | P2 |
| **Test Data** | Mobile: `"abcd123456"` |
| **Steps** | `POST /api/v1/auth/otp/request/` with `{"mobile": "abcd123456"}` |
| **Expected Result** | HTTP 400; validation error |
| **Pass Criteria** | Status 400; error references `mobile` field |

---

### TC-AUTH-012
| Field | Detail |
|-------|--------|
| **Title** | Mobile number shorter than 10 digits rejected |
| **Module** | Authentication |
| **Type** | Functional |
| **Priority** | P2 |
| **Test Data** | Mobile: `"98765"` |
| **Steps** | `POST /api/v1/auth/otp/request/` with `{"mobile": "98765"}` |
| **Expected Result** | HTTP 400 |
| **Pass Criteria** | Status 400; field error on `mobile` |

---

### TC-AUTH-013
| Field | Detail |
|-------|--------|
| **Title** | Unauthenticated request to protected endpoint redirects to login |
| **Module** | Authentication |
| **Type** | Security |
| **Priority** | P1 |
| **Steps** | `GET /dashboard/` with no session cookie |
| **Expected Result** | HTTP 302 redirect to `/login/?next=/dashboard/` |
| **Pass Criteria** | Status 302; `next` parameter preserves original URL |

---

### TC-AUTH-014
| Field | Detail |
|-------|--------|
| **Title** | Unauthenticated API request returns 401 JSON |
| **Module** | Authentication |
| **Type** | Security |
| **Priority** | P1 |
| **Steps** | `GET /api/v1/referrals/` with `Accept: application/json` and no session cookie |
| **Expected Result** | HTTP 401 JSON response |
| **Pass Criteria** | Status 401; `{"status": "error", "error": {"code": "NOT_AUTHENTICATED"}}` |

---

## MODULE 2: FACILITY REGISTRY

---

### TC-FAC-001
| Field | Detail |
|-------|--------|
| **Title** | SADMIN creates a new facility with valid data |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FAC-01 |
| **Preconditions** | Logged in as SADMIN (user `9000000008`) |
| **Test Data** | `{"facility_name": "PHC Miryalaguda", "short_code": "PHC-MRY-001", "tier": "PHC", "district": "Nalgonda", "mandal": "Miryalaguda", "address": "Main Road, Miryalaguda, Nalgonda", "latitude": 16.8726, "longitude": 79.5659, "contact_number": "08682222333", "total_beds": 6}` |
| **Steps** | 1. `POST /api/v1/facilities/` with above data <br> 2. Assert HTTP status <br> 3. Query DB: `SELECT ST_AsText(gps_location) FROM facility WHERE short_code='PHC-MRY-001'` <br> 4. Verify PostGIS point |
| **Expected Result** | HTTP 201; facility created; GPS stored as POINT(79.5659 16.8726) |
| **Pass Criteria** | Status 201; `facility_id` returned; DB row has correct geometry |

---

### TC-FAC-002
| Field | Detail |
|-------|--------|
| **Title** | Non-SADMIN cannot create a facility |
| **Module** | Facility Registry |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | RBAC |
| **Preconditions** | Logged in as MO (role = `MO`) |
| **Steps** | `POST /api/v1/facilities/` with valid facility data |
| **Expected Result** | HTTP 403 |
| **Pass Criteria** | Status 403; no DB row created |

---

### TC-FAC-003
| Field | Detail |
|-------|--------|
| **Title** | Duplicate `short_code` is rejected |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Facility with `short_code = "DH-NLG-001"` already exists |
| **Test Data** | New facility with `short_code = "DH-NLG-001"` |
| **Steps** | `POST /api/v1/facilities/` with duplicate short_code |
| **Expected Result** | HTTP 400; uniqueness error on `short_code` |
| **Pass Criteria** | Status 400; error references `short_code` |

---

### TC-FAC-004
| Field | Detail |
|-------|--------|
| **Title** | Valid CSV bulk import creates all facilities |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FAC-05 |
| **Preconditions** | Logged in as FDA (`9000000005`); CSV file `valid_10_facilities.csv` prepared with 10 rows, all required columns, valid GPS |
| **Test Data** | File: `valid_10_facilities.csv` |
| **Steps** | 1. `POST /api/v1/facilities/import/` (multipart) with CSV file <br> 2. Assert HTTP status <br> 3. Query DB: count facilities with `short_code` matching codes in CSV <br> 4. Query `ImportLog` table |
| **Expected Result** | HTTP 200; 10 facilities created; ImportLog status = `SUCCESS` |
| **Pass Criteria** | Status 200; DB count +10; ImportLog: `rows_processed=10`, `rows_created=10`, `status='SUCCESS'` |

---

### TC-FAC-005
| Field | Detail |
|-------|--------|
| **Title** | Valid Excel (.xlsx) bulk import |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | Same as TC-FAC-004 but using Excel file |
| **Test Data** | File: `valid_5_facilities.xlsx` |
| **Steps** | `POST /api/v1/facilities/import/` with `.xlsx` file |
| **Expected Result** | HTTP 200; 5 facilities created |
| **Pass Criteria** | Status 200; ImportLog status `SUCCESS` |

---

### TC-FAC-006
| Field | Detail |
|-------|--------|
| **Title** | Import CSV missing required column — entire import rejected |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FAC-05 |
| **Test Data** | CSV file with all columns except `tier` |
| **Steps** | 1. Upload CSV without `tier` column <br> 2. Assert HTTP status <br> 3. Assert DB unchanged |
| **Expected Result** | HTTP 400; error lists missing column; 0 facilities created |
| **Pass Criteria** | Status 400; error message contains `"tier"`; facility count unchanged; ImportLog status `FAILURE` |

---

### TC-FAC-007
| Field | Detail |
|-------|--------|
| **Title** | Import CSV with row-level errors — no rows committed (all-or-nothing) |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FAC-05 |
| **Test Data** | CSV with 5 rows: rows 1–3 valid; row 4 has invalid tier `"ZONE"`; row 5 has GPS `(999, 999)` outside India |
| **Steps** | 1. Upload CSV <br> 2. Check response body for row errors <br> 3. Count DB facilities |
| **Expected Result** | HTTP 400; errors list row 4 (bad tier) and row 5 (bad GPS); 0 rows committed |
| **Pass Criteria** | Status 400; error report has 2 entries; DB count unchanged; ImportLog `PARTIAL_FAILURE` |

---

### TC-FAC-008
| Field | Detail |
|-------|--------|
| **Title** | Import updates existing facility when `short_code` matches |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | `DH-NLG-001` already in DB with `total_beds = 200` |
| **Test Data** | CSV with `short_code = "DH-NLG-001"` and `total_beds = 250` |
| **Steps** | 1. Upload CSV with updated `total_beds` <br> 2. Query DB: `total_beds` for `DH-NLG-001` |
| **Expected Result** | `total_beds` updated to 250; no duplicate row |
| **Pass Criteria** | DB `total_beds = 250`; `facility` table row count unchanged; ImportLog `rows_updated = 1` |

---

### TC-FAC-009
| Field | Detail |
|-------|--------|
| **Title** | FDA updates bed availability |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-BED-01 |
| **Preconditions** | Logged in as FDA (`9000000005`) assigned to `DH-NLG-001` (total_beds = 200) |
| **Test Data** | `{"occupied_beds": 120}` |
| **Steps** | 1. `POST /api/v1/facilities/<dh_nlg_001_id>/availability/` with `{"occupied_beds": 120}` <br> 2. Assert response body <br> 3. Query `facility_availability` table — verify new row appended |
| **Expected Result** | HTTP 200; `available_beds = 80`; new row in `facility_availability` |
| **Pass Criteria** | Status 200; `available_beds = 200 - 120 = 80`; DB has new row (not an UPDATE) |

---

### TC-FAC-010
| Field | Detail |
|-------|--------|
| **Title** | FDA cannot update bed availability for a different facility |
| **Module** | Facility Registry |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | RBAC — facility scoping |
| **Preconditions** | FDA assigned to `DH-NLG-001`; `AH-KRM-001` is a different facility |
| **Steps** | `POST /api/v1/facilities/<ah_krm_001_id>/availability/` with `{"occupied_beds": 50}` |
| **Expected Result** | HTTP 403 |
| **Pass Criteria** | Status 403; no DB row created for `AH-KRM-001` |

---

### TC-FAC-011
| Field | Detail |
|-------|--------|
| **Title** | Occupied beds cannot exceed total beds |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-BED-02 |
| **Preconditions** | `DH-NLG-001` total_beds = 200; logged in as FDA |
| **Test Data** | `{"occupied_beds": 201}` |
| **Steps** | `POST /api/v1/facilities/<id>/availability/` with `{"occupied_beds": 201}` |
| **Expected Result** | HTTP 400; validation error |
| **Pass Criteria** | Status 400; error: "Occupied beds cannot exceed total beds (200)" |

---

### TC-FAC-012
| Field | Detail |
|-------|--------|
| **Title** | Negative occupied beds rejected |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P2 |
| **Test Data** | `{"occupied_beds": -5}` |
| **Steps** | `POST /api/v1/facilities/<id>/availability/` with negative value |
| **Expected Result** | HTTP 400 |
| **Pass Criteria** | Status 400; error on `occupied_beds` field |

---

### TC-FAC-013
| Field | Detail |
|-------|--------|
| **Title** | SUPT marks specialty unavailable with reason and restoration date |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-SPEC-02 |
| **Preconditions** | Logged in as SUPT at `DH-NLG-001`; Cardiology `is_active = true` |
| **Test Data** | `{"is_active": false, "unavail_reason": "Cardiologist on leave", "restoration_date": "2026-07-15"}` |
| **Steps** | 1. `POST /api/v1/facilities/<id>/specialties/<cardiology_id>/` with above data <br> 2. Query `FacilitySpecialty` for DH-NLG-001/Cardiology <br> 3. Run Facility Finder for Cardiology from Nalgonda <br> 4. Assert DH-NLG-001 absent from results |
| **Expected Result** | `is_active = false`; facility excluded from Finder |
| **Pass Criteria** | DB: `is_active = false`; Finder results do not contain DH-NLG-001 |

---

### TC-FAC-014
| Field | Detail |
|-------|--------|
| **Title** | Stale data warning level changes at correct thresholds |
| **Module** | Facility Registry |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-BED-04 |
| **Preconditions** | 4 test facilities with `updated_at` set to: now-1h, now-18h, now-30h, now-50h |
| **Steps** | 1. Run Finder including all 4 facilities <br> 2. Check `stale_level` in each FinderResult |
| **Expected Result** | now-1h → GREEN; now-18h → YELLOW; now-30h → ORANGE; now-50h → RED |
| **Pass Criteria** | All 4 stale levels correctly returned in Finder response |

---

## MODULE 3: FACILITY FINDER ENGINE

---

### TC-FIND-001
| Field | Detail |
|-------|--------|
| **Title** | Finder returns ranked results for valid condition and urgency |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FIND-01, SRS-FIND-05, SRS-FIND-06 |
| **Preconditions** | Logged in as MO at `PHC-NLG-001`; `DH-NLG-001` (12.3 km, 80 beds) and `DH-KMR-001` (45 km, 70 beds) both have Cardiology active and fresh bed data; `ConditionSpecialtyMap` has "Chest Pain" → Cardiology |
| **Test Data** | `mandal=Nalgonda, district=Nalgonda, condition_label=Chest Pain, urgency=Urgent` |
| **Steps** | 1. `POST /finder/search/` with above data <br> 2. Assert result count <br> 3. Assert result[0] is DH-NLG-001 (closer) <br> 4. Assert result[1] is DH-KMR-001 (farther) <br> 5. Assert no SC or PHC facilities in results |
| **Expected Result** | DH-NLG-001 first (closest); only CHC/AH/DH/TH tier shown |
| **Pass Criteria** | result[0].facility == DH-NLG-001; result[0].distance_km < result[1].distance_km; no tier SC/PHC in results |

---

### TC-FIND-002
| Field | Detail |
|-------|--------|
| **Title** | Finder only shows facilities at higher tier than referring facility |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FIND-05 |
| **Preconditions** | Referring facility is `CHC-SNG-001` (tier=CHC); test has SC, PHC, CHC, AH, DH facilities all with Pediatrics |
| **Test Data** | `mandal=Sangareddy, district=Sangareddy, condition_label=Child Fever, urgency=Routine` |
| **Steps** | Run Finder; inspect tier of each result |
| **Expected Result** | Only AH, DH, TH tier facilities returned |
| **Pass Criteria** | All results have tier in {AH, DH, TH}; no SC, PHC, CHC |

---

### TC-FIND-003
| Field | Detail |
|-------|--------|
| **Title** | Finder excludes referring facility from its own results |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FIND-05 |
| **Preconditions** | MO logged in at `DH-NLG-001`; DH-NLG-001 has General Medicine specialty |
| **Steps** | Run Finder for General Medicine from DH-NLG-001 |
| **Expected Result** | DH-NLG-001 does NOT appear in results |
| **Pass Criteria** | No result has `facility_id == DH-NLG-001` |

---

### TC-FIND-004
| Field | Detail |
|-------|--------|
| **Title** | Finder expands to neighbouring districts when in-district results < 3 |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FIND-09 |
| **Preconditions** | Only 1 Neurology facility in Nalgonda district; Sangareddy district (neighbour) has 2 Neurology facilities; `NeighbouringDistrict` table has Nalgonda↔Sangareddy mapping |
| **Steps** | 1. Run Finder for Neurology from PHC-NLG-001 <br> 2. Assert in-district count = 1 <br> 3. Assert total results include Sangareddy facilities <br> 4. Assert those results have `outside_district = true` |
| **Expected Result** | District expansion triggered; out-of-district results included and flagged |
| **Pass Criteria** | Results include Sangareddy facilities; `outside_district = true` flag set on them |

---

### TC-FIND-005
| Field | Detail |
|-------|--------|
| **Title** | Zero-bed facility excluded from non-Emergency results |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FIND-07 |
| **Preconditions** | `DH-NLG-001` has `occupied_beds = total_beds = 200` (0 available), fresh data; `DH-KMR-001` has 70 available |
| **Test Data** | Urgency: `Urgent` |
| **Steps** | Run Finder for Cardiology, urgency=Urgent |
| **Expected Result** | DH-NLG-001 NOT in results; DH-KMR-001 IS in results |
| **Pass Criteria** | No result with `facility_id == DH-NLG-001`; DH-KMR-001 present |

---

### TC-FIND-006
| Field | Detail |
|-------|--------|
| **Title** | Zero-bed facility INCLUDED for Emergency with at-capacity flag |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FIND-07 |
| **Preconditions** | `DH-NLG-001` has 0 available beds, fresh data |
| **Test Data** | Urgency: `Emergency` |
| **Steps** | Run Finder for Cardiology, urgency=Emergency |
| **Expected Result** | DH-NLG-001 IS included; `is_at_capacity = true` |
| **Pass Criteria** | Result for DH-NLG-001 present; `is_at_capacity = true`; `available_beds = 0` |

---

### TC-FIND-007
| Field | Detail |
|-------|--------|
| **Title** | Finder returns max 5 results even when more match |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-FIND-08 |
| **Preconditions** | 10 General Medicine-capable DH/TH facilities within 100 km, all with available beds |
| **Steps** | Run Finder for General Medicine |
| **Expected Result** | Exactly 5 results returned |
| **Pass Criteria** | `len(results) == 5` |

---

### TC-FIND-008
| Field | Detail |
|-------|--------|
| **Title** | Finder with ICD-10 code resolves to correct specialty |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-FIND-03 |
| **Preconditions** | `ConditionSpecialtyMap` has ICD-10 range `I20-I25` → Cardiology |
| **Test Data** | `icd10_code=I21, condition_label=` (empty) |
| **Steps** | Run Finder with only `icd10_code=I21` |
| **Expected Result** | Cardiology-capable facilities returned |
| **Pass Criteria** | All results have Cardiology in their `matched_specialties` list |

---

### TC-FIND-009
| Field | Detail |
|-------|--------|
| **Title** | Finder returns NO_SPECIALTY_MAPPING for unknown condition |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-FIND-02 |
| **Test Data** | `condition_label=Unknown Rare Syndrome XYZ, icd10_code=` |
| **Steps** | Run Finder with unmapped condition |
| **Expected Result** | Empty results; status code `NO_SPECIALTY_MAPPING` |
| **Pass Criteria** | `results = []`; `status = "NO_SPECIALTY_MAPPING"`; informative UI message shown |

---

### TC-FIND-010
| Field | Detail |
|-------|--------|
| **Title** | Finder ranks by distance ascending when beds are equal |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P1 |
| **Preconditions** | Two DH facilities both have 50 available beds; one is 10 km away, other 25 km away |
| **Steps** | Run Finder; check order of two DH results |
| **Expected Result** | 10 km facility appears before 25 km facility |
| **Pass Criteria** | `results[0].distance_km < results[1].distance_km` when beds equal |

---

### TC-FIND-011
| Field | Detail |
|-------|--------|
| **Title** | Finder ranks by available beds descending when distances are similar |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | Two DH facilities at exactly same distance; one has 80 beds, other has 20 beds |
| **Steps** | Run Finder |
| **Expected Result** | Facility with 80 available beds appears first |
| **Pass Criteria** | `results[0].available_beds > results[1].available_beds` when distance equal |

---

### TC-FIND-012
| Field | Detail |
|-------|--------|
| **Title** | Override reason required when referring to non-top-3 Finder result |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-FIND-12 |
| **Preconditions** | Finder returns 5 results; staff selects result[4] (not in top 3) |
| **Steps** | 1. Run Finder; note result[4] facility_id <br> 2. `POST /api/v1/referrals/` with `receiving_facility_id = result[4].facility_id` and no `override_reason` <br> 3. Assert 400 <br> 4. Resubmit with `override_reason = "Patient family prefers this facility"` <br> 5. Assert 201 |
| **Expected Result** | Without override: 400; with override: 201 |
| **Pass Criteria** | Step 3: status 400, error references `override_reason`; Step 5: status 201 |

---

### TC-FIND-013
| Field | Detail |
|-------|--------|
| **Title** | Facility with no bed data ever shows RED stale warning |
| **Module** | Facility Finder |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | `DH-TEST-001` exists with Cardiology but has NO entries in `facility_availability` |
| **Steps** | Run Finder including DH-TEST-001 |
| **Expected Result** | DH-TEST-001 in results; `stale_level = "RED"`; `available_beds = null` |
| **Pass Criteria** | `stale_level == "RED"`; `last_updated == null` |

---

## MODULE 4: PATIENT

---

### TC-PAT-001
| Field | Detail |
|-------|--------|
| **Title** | MO registers a new patient with all required fields |
| **Module** | Patient |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-PAT-01 |
| **Preconditions** | Logged in as MO (`9000000002`) |
| **Test Data** | `{"full_name": "Rajamma Devi", "date_of_birth": "1980-03-15", "sex": "Female", "village": "Thunikipadu", "mandal": "Nalgonda", "district": "Nalgonda", "mobile_primary": "8000000001", "aadhaar": "000000001234"}` |
| **Steps** | 1. `POST /api/v1/patients/` with above data <br> 2. Assert HTTP status <br> 3. Query DB: `SELECT mobile_primary_hash, mobile_primary_masked, aadhaar_encrypted FROM patient WHERE patient_id = '<id>'` <br> 4. Check mobile_primary_hash is a 64-char hex string <br> 5. Check mobile_primary_masked = `"80XXXXX001"` <br> 6. Check aadhaar_encrypted is binary (not string `"000000001234"`) |
| **Expected Result** | HTTP 201; mobile hashed; Aadhaar encrypted; masked mobile correct |
| **Pass Criteria** | Status 201; `len(mobile_primary_hash) == 64`; `mobile_primary_masked == "80XXXXX001"`; `aadhaar_encrypted` is binary and NOT equal to `b"000000001234"` |

---

### TC-PAT-002
| Field | Detail |
|-------|--------|
| **Title** | Registering a patient with an already-used mobile number returns 409 |
| **Module** | Patient |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-PAT-02 |
| **Preconditions** | Patient with mobile `8000000001` already registered |
| **Test Data** | New patient with mobile `8000000001` (different name) |
| **Steps** | 1. `POST /api/v1/patients/` with `mobile_primary = "8000000001"` but different name <br> 2. Assert HTTP status |
| **Expected Result** | HTTP 409; error code `DUPLICATE` |
| **Pass Criteria** | Status 409; `"code": "DUPLICATE"`; second patient NOT in DB |

---

### TC-PAT-003
| Field | Detail |
|-------|--------|
| **Title** | Search patient by exact mobile number |
| **Module** | Patient |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-PAT-03 |
| **Preconditions** | Patient "Rajamma Devi" with mobile `8000000001` registered |
| **Test Data** | Query: `8000000001` |
| **Steps** | 1. `GET /api/v1/patients/search/?q=8000000001` <br> 2. Assert "Rajamma Devi" in results <br> 3. Assert `aadhaar` field NOT in response (or masked) |
| **Expected Result** | Patient found; Aadhaar not exposed |
| **Pass Criteria** | Results contain patient with `full_name = "Rajamma Devi"`; response body does NOT contain `"000000001234"` |

---

### TC-PAT-004
| Field | Detail |
|-------|--------|
| **Title** | Search patient by partial name (full-text search) |
| **Module** | Patient |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-PAT-03 |
| **Test Data** | Query: `Rajamma` |
| **Steps** | `GET /api/v1/patients/search/?q=Rajamma` |
| **Expected Result** | "Rajamma Devi" returned |
| **Pass Criteria** | At least 1 result; result includes `full_name = "Rajamma Devi"` |

---

### TC-PAT-005
| Field | Detail |
|-------|--------|
| **Title** | Patient registration without Aadhaar is permitted |
| **Module** | Patient |
| **Type** | Functional |
| **Priority** | P2 |
| **Test Data** | Patient data without `aadhaar` field |
| **Steps** | `POST /api/v1/patients/` without aadhaar field |
| **Expected Result** | HTTP 201; `aadhaar_encrypted = null` in DB |
| **Pass Criteria** | Status 201; patient created; DB aadhaar_encrypted is NULL |

---

### TC-PAT-006
| Field | Detail |
|-------|--------|
| **Title** | Aadhaar decryption round-trip is correct |
| **Module** | Patient |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC04 |
| **Steps** | 1. Register patient with Aadhaar `000000001234` <br> 2. Call `decrypt_aadhaar(patient.aadhaar_encrypted)` in unit test <br> 3. Assert decrypted value == `"000000001234"` |
| **Expected Result** | Encrypt → store → decrypt gives original value |
| **Pass Criteria** | `decrypt_aadhaar(encrypt_aadhaar("000000001234")) == "000000001234"` |
| **Notes** | Unit test in `test_encryption.py` |

---

### TC-PAT-007
| Field | Detail |
|-------|--------|
| **Title** | Age calculated correctly from date of birth |
| **Module** | Patient |
| **Type** | Functional |
| **Priority** | P3 |
| **Test Data** | DOB: `1980-03-15` (today is 2026-06-29) |
| **Steps** | Register patient; check `patient.age` property |
| **Expected Result** | Age = 46 |
| **Pass Criteria** | `patient.age == 46` |

---

### TC-PAT-008
| Field | Detail |
|-------|--------|
| **Title** | ASHA cannot view patients registered by a different facility |
| **Module** | Patient |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | RBAC — facility scoping |
| **Preconditions** | Patient registered by PHC-NLG-001 staff; ASHA logged in at CHC-SNG-001 |
| **Steps** | 1. Get patient_id registered by PHC-NLG-001 <br> 2. `GET /api/v1/patients/<patient_id>/` as ASHA from CHC-SNG-001 |
| **Expected Result** | HTTP 403 or 404 |
| **Pass Criteria** | Cross-facility patient not accessible |

---

### TC-PAT-009
| Field | Detail |
|-------|--------|
| **Title** | Mobile number not stored in plaintext anywhere |
| **Module** | Patient |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-DP01 |
| **Test Data** | Mobile: `8000000001` |
| **Steps** | 1. Register patient with mobile `8000000001` <br> 2. Query entire `patient` table: `SELECT * FROM patient WHERE patient_id = '<id>'` <br> 3. Search application logs for string `"8000000001"` |
| **Expected Result** | `"8000000001"` does not appear in any DB column or log file |
| **Pass Criteria** | DB: `mobile_primary_hash` is 64-char hex; `mobile_primary_masked` is `"80XXXXX001"`; logs: no match for `8000000001` |

---

*Continued in Part 2: Referral Module · State Machine · SMS · Notifications · Ambulance*
