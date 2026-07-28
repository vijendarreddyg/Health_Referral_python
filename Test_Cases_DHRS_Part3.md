# Test Cases Document — DHRS
## Part 3 of 3: RBAC & Security · Analytics · Administration · Non-Functional · UAT · Traceability

**Version:** 1.0 | **Date:** 2026-06-29 | **Parent:** Test Strategy and Plan v1.0

---

## MODULE 11: RBAC AND SECURITY

---

### TC-SEC-001
| Field | Detail |
|-------|--------|
| **Title** | Each role can only access its permitted screens |
| **Module** | RBAC |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-AUTH-07 |
| **Test Data** | Run this matrix for all 8 roles |

| Screen / Action | ASHA | MO | SPEC | COUNTER | FDA | SUPT | DHO | SADMIN | Expected for blocked |
|----------------|------|----|------|---------|-----|------|-----|--------|---------------------|
| Use Facility Finder | ✓ | ✓ | — | — | — | — | — | ✓ | 403 |
| Register Patient | ✓ | ✓ | — | ✓ | — | — | — | ✓ | 403 |
| Create Referral | ✓ | ✓ | — | — | — | — | — | — | 403 |
| Cancel Referral | ✓ | ✓ | — | — | — | — | — | ✓ | 403 |
| Acknowledge Referral | — | — | ✓ | ✓ | — | ✓ | — | — | 403 |
| Accept Referral | — | — | ✓ | — | — | ✓ | — | — | 403 |
| Defer Referral | — | — | ✓ | — | — | ✓ | — | — | 403 |
| Record Outcome | — | — | ✓ | — | — | — | — | — | 403 |
| Update Bed Count | — | — | — | — | ✓ | ✓ | — | — | 403 |
| Import Facility Data | — | — | — | — | ✓ | — | — | ✓ | 403 |
| View District Dashboard | — | — | — | — | — | — | ✓ | ✓ | 403 |
| View State Dashboard | — | — | — | — | — | — | — | ✓ | 403 |
| Edit System Config | — | — | — | — | — | — | — | ✓ | 403 |
| Manage Users | — | — | — | — | — | SUPT¹ | DHO² | ✓ | 403 |

**Steps:** For each (role, action) cell marked —: login as that role; attempt that action; assert 403.
**Pass Criteria:** All blocked combinations return HTTP 403; zero over-privilege observed.

---

### TC-SEC-002
| Field | Detail |
|-------|--------|
| **Title** | Facility-scoped role cannot access data from another facility |
| **Module** | RBAC |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC08 |
| **Test Cases (sub-tests):** | |
| SEC-002a | MO at PHC-NLG-001 tries to GET referral from CHC-SNG-001 → 403/404 |
| SEC-002b | SPEC at DH-NLG-001 tries to accept referral addressed to AH-KRM-001 → 403 |
| SEC-002c | FDA at DH-NLG-001 tries to update beds at AH-KRM-001 → 403 |
| SEC-002d | COUNTER at DH-NLG-001 tries to mark-arrived referral at DH-KMR-001 → 403 |
| **Pass Criteria** | All sub-tests return 403; no cross-facility data returned |

---

### TC-SEC-003
| Field | Detail |
|-------|--------|
| **Title** | DHO scoped to own district — cannot view another district's data |
| **Module** | RBAC |
| **Type** | Security |
| **Priority** | P1 |
| **Preconditions** | DHO-Nalgonda logged in; Karimnagar district has referrals |
| **Steps** | 1. `GET /analytics/district/?district=Karimnagar` <br> 2. Assert 403 or empty results scoped to Nalgonda |
| **Pass Criteria** | No Karimnagar data returned to Nalgonda DHO |

---

### TC-SEC-004
| Field | Detail |
|-------|--------|
| **Title** | IDOR — referral not accessible by unrelated facility staff |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC08 |
| **Steps** | 1. Login as MO at PHC-NLG-001 <br> 2. Obtain referral_id of a referral from CHC-SNG-001 (e.g., `TS-CHC-SNG-2026-00000001`) <br> 3. `GET /api/v1/referrals/TS-CHC-SNG-2026-00000001/` <br> 4. Assert 403 or 404 |
| **Pass Criteria** | Status 403 or 404; no referral data returned |

---

### TC-SEC-005
| Field | Detail |
|-------|--------|
| **Title** | SQL injection in patient search is neutralised |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | OWASP A03 |
| **Test Data** | `q = "' OR '1'='1"` |
| **Steps** | 1. `GET /api/v1/patients/search/?q=' OR '1'='1` <br> 2. Assert no SQL error <br> 3. Assert no unexpected data returned <br> 4. Inspect Django query log: assert parameterised query used |
| **Pass Criteria** | HTTP 200 with empty results; no error; parameterised query in DB log |

---

### TC-SEC-006
| Field | Detail |
|-------|--------|
| **Title** | SQL injection in referral ID search is neutralised |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **Steps** | `GET /api/v1/referrals/TS-'; DROP TABLE referral;--/` |
| **Pass Criteria** | Status 404; no DB error; `referral` table still exists |

---

### TC-SEC-007
| Field | Detail |
|-------|--------|
| **Title** | XSS in referral chief_complaint is escaped in HTML output |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | OWASP A07 |
| **Test Data** | `chief_complaint = "<script>document.title='HACKED'</script>"` |
| **Steps** | 1. Create referral with XSS payload in `chief_complaint` <br> 2. Navigate to referral detail page <br> 3. Assert no JS executes (page title unchanged) <br> 4. Inspect HTML source: assert payload is HTML-escaped |
| **Pass Criteria** | No JS execution; HTML shows `&lt;script&gt;` not raw `<script>` |

---

### TC-SEC-008
| Field | Detail |
|-------|--------|
| **Title** | XSS in patient full_name is escaped |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **Test Data** | `full_name = "<img src=x onerror=alert(1)>"` |
| **Steps** | 1. Register patient with XSS name <br> 2. View patient in search results <br> 3. Assert no alert box |
| **Pass Criteria** | No JS execution; name rendered as escaped text |

---

### TC-SEC-009
| Field | Detail |
|-------|--------|
| **Title** | CSRF token required for all state-changing requests |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC07 |
| **Steps** | 1. Login as MO <br> 2. `POST /api/v1/referrals/` with valid data but no `X-CSRFToken` header and no CSRF cookie <br> 3. Assert 403 |
| **Pass Criteria** | Status 403; no referral created |

---

### TC-SEC-010
| Field | Detail |
|-------|--------|
| **Title** | All required security headers present in HTTP responses |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC02 |
| **Steps** | 1. `GET /` (any page) <br> 2. Inspect response headers |

| Header | Required Value |
|--------|---------------|
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` |
| `X-Frame-Options` | `DENY` |
| `X-Content-Type-Options` | `nosniff` |
| `Content-Security-Policy` | Must contain `default-src 'self'` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |

**Pass Criteria:** All 5 headers present with correct values on every response |

---

### TC-SEC-011
| Field | Detail |
|-------|--------|
| **Title** | No Aadhaar number appears in any log file |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-DP02 |
| **Test Data** | Aadhaar: `000000001234` |
| **Steps** | 1. Register patient with Aadhaar `000000001234` <br> 2. Search all log files: `grep -r "000000001234" /var/log/dhrs/` <br> 3. Search Django ORM query log |
| **Pass Criteria** | Zero matches for `000000001234` in any log |

---

### TC-SEC-012
| Field | Detail |
|-------|--------|
| **Title** | No mobile number appears in any URL (path or query string) |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC09 |
| **Steps** | 1. Login; navigate all DHRS pages <br> 2. Collect all URLs visited (browser history / proxy log) <br> 3. Search for mobile number pattern `[6-9]\d{9}` in all URLs |
| **Pass Criteria** | Zero matches — no mobile number in any URL path or query parameter |

---

### TC-SEC-013
| Field | Detail |
|-------|--------|
| **Title** | File upload — MIME type validated by magic bytes, not extension |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC06 |
| **Test Data** | PHP file content renamed to `.jpg` extension |
| **Steps** | 1. Create file: write `<?php phpinfo(); ?>` into `malicious.jpg` <br> 2. Upload as referral attachment <br> 3. Assert rejection |
| **Pass Criteria** | Status 400; "File type not permitted"; file not in object store |

---

### TC-SEC-014
| Field | Detail |
|-------|--------|
| **Title** | EICAR test virus file rejected by ClamAV |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC06 |
| **Test Data** | EICAR string: `X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*` saved as `test.pdf` |
| **Steps** | 1. Upload EICAR file as referral attachment <br> 2. Assert rejection |
| **Pass Criteria** | Status 400; "File failed virus scan"; file not stored |

---

### TC-SEC-015
| Field | Detail |
|-------|--------|
| **Title** | Presigned attachment URL expires after 30 minutes |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P2 |
| **Steps** | 1. Upload valid attachment <br> 2. Get presigned URL from API <br> 3. Wait 31 minutes (or manipulate URL expiry in test) <br> 4. Access expired URL <br> 5. Assert access denied |
| **Pass Criteria** | Expired URL returns 403 from object store |

---

### TC-SEC-016
| Field | Detail |
|-------|--------|
| **Title** | Session cookie has HttpOnly, Secure, SameSite=Strict attributes |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-SEC05 |
| **Steps** | 1. Login <br> 2. Inspect `Set-Cookie` response header |
| **Pass Criteria** | Header contains `HttpOnly`; `Secure`; `SameSite=Strict` |

---

### TC-SEC-017
| Field | Detail |
|-------|--------|
| **Title** | Patient_id not guessable — UUID v4 format |
| **Module** | Security |
| **Type** | Security |
| **Priority** | P2 |
| **Steps** | Register 3 patients; inspect patient_ids |
| **Pass Criteria** | All patient_ids match UUID v4 format (`[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}`); not sequential integers |

---

## MODULE 12: ANALYTICS AND DASHBOARDS

---

### TC-ANA-001
| Field | Detail |
|-------|--------|
| **Title** | MO facility dashboard shows correct referral counts |
| **Module** | Analytics |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-ANA-01 |
| **Preconditions** | PHC-NLG-001 has: 5 CREATED, 3 ACCEPTED, 2 CANCELLED referrals in last 30 days |
| **Steps** | 1. Login as MO at PHC-NLG-001 <br> 2. `GET /analytics/facility/` <br> 3. Assert counts in response |
| **Pass Criteria** | `total = 10`; `by_status.CREATED = 5`; `by_status.ACCEPTED = 3`; `by_status.CANCELLED = 2` |

---

### TC-ANA-002
| Field | Detail |
|-------|--------|
| **Title** | DHO dashboard shows only own district data |
| **Module** | Analytics |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | SRS-ANA-02 |
| **Preconditions** | Nalgonda has 20 referrals; Karimnagar has 15 referrals; logged in as DHO-Nalgonda |
| **Steps** | 1. `GET /analytics/district/` <br> 2. Assert total reflects Nalgonda only <br> 3. Assert no Karimnagar facility names in results |
| **Pass Criteria** | `total = 20`; no Karimnagar data |

---

### TC-ANA-003
| Field | Detail |
|-------|--------|
| **Title** | SADMIN sees state-wide referral totals |
| **Module** | Analytics |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | 5 districts each with 10 referrals = 50 total |
| **Steps** | 1. Login as SADMIN <br> 2. `GET /analytics/state/` <br> 3. Assert total across all districts |
| **Pass Criteria** | `total >= 50`; multiple districts listed |

---

### TC-ANA-004
| Field | Detail |
|-------|--------|
| **Title** | Average acknowledgement time calculation is correct |
| **Module** | Analytics |
| **Type** | Functional |
| **Priority** | P2 |
| **Preconditions** | 2 referrals at DH-NLG-001: one acknowledged 30 min after creation; one 90 min after |
| **Steps** | 1. Calculate `avg_acknowledgement_time_hours(DH-NLG-001)` <br> 2. Expected: (0.5 + 1.5) / 2 = 1.0 hour |
| **Pass Criteria** | Returns `1.0` |

---

### TC-ANA-005
| Field | Detail |
|-------|--------|
| **Title** | Incoming referrals dashboard at receiving facility shows urgent referrals first |
| **Module** | Analytics |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-ANA-03 |
| **Preconditions** | DH-NLG-001 has incoming referrals: 2 Emergency, 3 Urgent, 5 Routine — all CREATED |
| **Steps** | 1. Login as SPEC at DH-NLG-001 <br> 2. `GET /referrals/incoming/` <br> 3. Assert Emergency referrals listed first |
| **Pass Criteria** | First 2 results have `urgency = Emergency`; next 3 have `urgency = Urgent` |

---

### TC-ANA-006
| Field | Detail |
|-------|--------|
| **Title** | Analytics queries use read replica (not primary DB) |
| **Module** | Analytics |
| **Type** | Functional |
| **Priority** | P2 |
| **Steps** | 1. Enable PostgreSQL query logging on both primary and replica <br> 2. Run `GET /analytics/district/` <br> 3. Assert query appears in replica log <br> 4. Assert query does NOT appear in primary log |
| **Pass Criteria** | Analytics query routed to replica |

---

## MODULE 13: ADMINISTRATION

---

### TC-ADM-001
| Field | Detail |
|-------|--------|
| **Title** | Audit log created for referral creation |
| **Module** | Administration |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-ADM-01 |
| **Steps** | 1. Login as MO; create referral <br> 2. Query `audit_log`: `SELECT * FROM audit_log WHERE action_type = 'CREATE_REFERRAL' ORDER BY logged_at DESC LIMIT 1` |
| **Pass Criteria** | Row exists with `action_type = CREATE_REFERRAL`; `user_id` = MO's user_id; `facility_id` = PHC-NLG-001; `ip_address_masked` in format `x.x.x.xxx` |

---

### TC-ADM-002
| Field | Detail |
|-------|--------|
| **Title** | Audit log created for user login |
| **Module** | Administration |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-ADM-01 |
| **Steps** | 1. Login via OTP <br> 2. Query `audit_log` for `action_type = USER_LOGIN` |
| **Pass Criteria** | Row exists; `user_id` correct; `ip_address_masked` masked |

---

### TC-ADM-003
| Field | Detail |
|-------|--------|
| **Title** | Audit log created for bed data update |
| **Module** | Administration |
| **Type** | Functional |
| **Priority** | P2 |
| **Steps** | 1. Login as FDA; update bed data <br> 2. Query `audit_log` for `action_type = UPDATE_BED_DATA` |
| **Pass Criteria** | Row with correct user_id and facility_id |

---

### TC-ADM-004
| Field | Detail |
|-------|--------|
| **Title** | SADMIN can update system configuration |
| **Module** | Administration |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-ADM-03 |
| **Steps** | 1. Login as SADMIN <br> 2. `PUT /api/v1/admin/config/BED_STALE_THRESHOLD_HOURS/` with `{"value": "24"}` <br> 3. Assert 200 <br> 4. `SystemConfig.get('BED_STALE_THRESHOLD_HOURS')` = `"24"` <br> 5. Verify Redis cache cleared: subsequent Finder uses 24h threshold |
| **Pass Criteria** | Status 200; DB updated; Redis cache refreshed; Finder behaviour changes |

---

### TC-ADM-005
| Field | Detail |
|-------|--------|
| **Title** | Non-SADMIN cannot edit system configuration |
| **Module** | Administration |
| **Type** | Security |
| **Priority** | P1 |
| **Steps** | Login as DHO or MO; attempt PUT on system config endpoint |
| **Pass Criteria** | Status 403 |

---

### TC-ADM-006
| Field | Detail |
|-------|--------|
| **Title** | SADMIN can create a new user |
| **Module** | Administration |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-USR-01 |
| **Steps** | 1. Login as SADMIN <br> 2. `POST /api/v1/admin/users/` with `{"full_name": "Test User", "mobile": "9000000050", "role": "MO", "facility_id": "<phc_nlg_001_id>"}` <br> 3. Assert 201 <br> 4. Query `dhrs_user` table <br> 5. Assert mobile stored as hash |
| **Pass Criteria** | Status 201; `mobile_hash` is 64-char hex; `mobile_primary_masked = "90XXXXX050"` |

---

### TC-ADM-007
| Field | Detail |
|-------|--------|
| **Title** | SUPT can create staff within own facility only |
| **Module** | Administration |
| **Type** | Security |
| **Priority** | P1 |
| **SRS Ref** | RBAC |
| **Steps** | 1. Login as SUPT at DH-NLG-001 <br> 2. Create MO for DH-NLG-001 → assert 201 <br> 3. Create MO for AH-KRM-001 (different facility) → assert 403 |
| **Pass Criteria** | Own facility: 201; other facility: 403 |

---

### TC-ADM-008
| Field | Detail |
|-------|--------|
| **Title** | Deactivated user cannot login |
| **Module** | Administration |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-USR-03 |
| **Steps** | 1. Create user with mobile `9000000051` <br> 2. Deactivate: `PATCH /api/v1/admin/users/<id>/` with `{"is_active": false}` <br> 3. Attempt OTP login for `9000000051` <br> 4. Assert no OTP in Redis; no session created |
| **Pass Criteria** | No OTP issued; login silently rejected |

---

### TC-ADM-009
| Field | Detail |
|-------|--------|
| **Title** | Import log records all bulk import attempts |
| **Module** | Administration |
| **Type** | Functional |
| **Priority** | P2 |
| **Steps** | 1. Upload valid CSV (success) <br> 2. Upload invalid CSV (failure) <br> 3. Query `import_log` table <br> 4. Assert 2 entries: one SUCCESS, one FAILURE |
| **Pass Criteria** | 2 ImportLog rows; correct statuses; error_details populated for FAILURE |

---

## MODULE 14: NON-FUNCTIONAL TEST CASES

---

### TC-PERF-001
| Field | Detail |
|-------|--------|
| **Title** | Facility Finder response time ≤ 3s at p95 under 200 concurrent users |
| **Module** | Performance |
| **Type** | Performance |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-P01 |
| **Tool** | Locust |
| **Preconditions** | 500 facilities seeded across 33 districts with current bed data |
| **Steps** | 1. Run Locust with 200 users, ramp-up 30s, duration 5 minutes <br> 2. Task: `POST /finder/search/` with randomised mandal and condition <br> 3. Collect Locust report |
| **Pass Criteria** | p50 ≤ 1500ms; p95 ≤ 3000ms; p99 ≤ 5000ms; error rate < 0.1% |

---

### TC-PERF-002
| Field | Detail |
|-------|--------|
| **Title** | Referral creation response time ≤ 2s at p95 |
| **Module** | Performance |
| **Type** | Performance |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-P02 |
| **Steps** | Run Locust with 200 users; task = `POST /api/v1/referrals/`; 5 minutes |
| **Pass Criteria** | p95 ≤ 2000ms; 0 duplicate referral IDs in all created referrals |

---

### TC-PERF-003
| Field | Detail |
|-------|--------|
| **Title** | Facility Finder PostGIS query uses GIST index (not Seq Scan) |
| **Module** | Performance |
| **Type** | Performance |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-P01 |
| **Tool** | PostgreSQL EXPLAIN ANALYZE |
| **Steps** | 1. Run representative Finder query with `EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)` <br> 2. Inspect plan for `gps_location` index usage |
| **Pass Criteria** | Plan shows `Index Scan using idx_facility_gps` or `Bitmap Index Scan`; no `Seq Scan on facility`; total execution ≤ 500ms |

---

### TC-PERF-004
| Field | Detail |
|-------|--------|
| **Title** | System handles 500 concurrent users (stress test) |
| **Module** | Performance |
| **Type** | Performance |
| **Priority** | P2 |
| **SRS Ref** | SRS-NFR-S01 |
| **Steps** | 1. Ramp Locust to 500 users over 10 minutes; mixed workload: 40% Finder, 20% referral create, 30% dashboard, 10% bed update <br> 2. Observe system at peak <br> 3. Drop load back to 100 users; observe recovery |
| **Pass Criteria** | No crashes; p95 may exceed 3s at 500 users; system fully recovers within 60s of load drop |

---

### TC-PERF-005
| Field | Detail |
|-------|--------|
| **Title** | Bulk import of 1000 facility rows completes within 60 seconds |
| **Module** | Performance |
| **Type** | Performance |
| **Priority** | P2 |
| **Steps** | 1. Prepare CSV with 1000 valid facility rows <br> 2. Start timer; upload CSV; wait for completion <br> 3. Stop timer |
| **Pass Criteria** | Total time ≤ 60s; all 1000 rows committed |

---

### TC-PERF-006
| Field | Detail |
|-------|--------|
| **Title** | Page First Contentful Paint ≤ 3s on simulated 3G |
| **Module** | Performance |
| **Type** | Performance |
| **Priority** | P2 |
| **SRS Ref** | SRS-NFR-P03 |
| **Tool** | Chrome Lighthouse (3G throttling) |
| **Steps** | 1. Run Lighthouse on: Dashboard, Finder form, Referral list <br> 2. Set network: Slow 3G (1.6 Mbps download) |
| **Pass Criteria** | FCP ≤ 3000ms on all 3 pages |

---

### TC-ACC-001
| Field | Detail |
|-------|--------|
| **Title** | WCAG 2.1 AA automated scan — zero Level A and AA violations |
| **Module** | Accessibility |
| **Type** | Accessibility |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-UX06 |
| **Tool** | axe-core via Playwright |
| **Pages to scan** | Login, OTP Verify, Dashboard, Finder form, Finder results, Referral form, Referral detail, Incoming referrals, Bed update, Notification list |
| **Steps** | Run `axe.run()` on each page; collect violations |
| **Pass Criteria** | Zero `violation` items with `impact` = `critical` or `serious`; zero Level A or AA rule failures |

---

### TC-ACC-002
| Field | Detail |
|-------|--------|
| **Title** | Telugu text renders correctly on Android Chrome (Noto Sans Telugu font) |
| **Module** | Accessibility |
| **Type** | Accessibility |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-L02 |
| **Device** | Physical Android phone (Chrome browser); minimum: Android 8 |
| **Steps** | 1. Set language to Telugu <br> 2. Navigate: Login page, Finder form, Finder results, Referral form, Incoming referrals dashboard <br> 3. On each page: take screenshot; visually inspect Telugu labels <br> 4. Check for: garbled characters, tofu boxes (□), text overflow, truncation |
| **Pass Criteria** | Telugu text renders correctly on all 5 pages; no tofu boxes; no truncation |

---

### TC-ACC-003
| Field | Detail |
|-------|--------|
| **Title** | All interactive elements reachable by keyboard Tab navigation |
| **Module** | Accessibility |
| **Type** | Accessibility |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-UX07 |
| **Steps** | 1. Open Login page; using only keyboard (no mouse) <br> 2. Tab through all focusable elements <br> 3. Assert focus indicator visible on each element <br> 4. Complete login flow using keyboard only <br> 5. Navigate to Finder; complete a search using keyboard only <br> 6. Navigate to Referral form; fill and submit using keyboard only |
| **Pass Criteria** | All actions completable with keyboard; focus indicator always visible; no keyboard trap |

---

### TC-ACC-004
| Field | Detail |
|-------|--------|
| **Title** | Screen reader announces page content correctly (NVDA + Chrome) |
| **Module** | Accessibility |
| **Type** | Accessibility |
| **Priority** | P2 |
| **Tool** | NVDA screen reader on Windows |
| **Steps** | 1. Open Login page with NVDA active <br> 2. Assert page title announced <br> 3. Tab to mobile input; assert label "Mobile Number" announced <br> 4. On Finder results: assert each facility card heading announced with distance and bed count |
| **Pass Criteria** | Labels, headings, form fields all announced correctly |

---

### TC-ACC-005
| Field | Detail |
|-------|--------|
| **Title** | Touch target size minimum 44×44px on mobile |
| **Module** | Accessibility |
| **Type** | Accessibility |
| **Priority** | P2 |
| **SRS Ref** | SRS-NFR-UX08 |
| **Steps** | 1. Open DHRS on Android Chrome <br> 2. Open DevTools (remote) <br> 3. Inspect CSS of all buttons and links: assert `min-height: 44px` and `min-width: 44px` |
| **Pass Criteria** | Zero interactive elements smaller than 44×44px |

---

### TC-ACC-006
| Field | Detail |
|-------|--------|
| **Title** | Language toggle persists across pages and sessions |
| **Module** | Accessibility |
| **Type** | Functional |
| **Priority** | P2 |
| **SRS Ref** | SRS-NFR-L04 |
| **Steps** | 1. Login; default language = English <br> 2. Toggle to Telugu <br> 3. Navigate to 3 different pages; assert Telugu on each <br> 4. Logout <br> 5. Login again <br> 6. Assert Telugu still active |
| **Pass Criteria** | Telugu persists across navigation and logout/login |

---

### TC-NFR-001
| Field | Detail |
|-------|--------|
| **Title** | Health check endpoint returns correct status |
| **Module** | Availability |
| **Type** | Functional |
| **Priority** | P1 |
| **SRS Ref** | SRS-NFR-A01 |
| **Steps** | 1. `GET /health/` when system fully operational <br> 2. `GET /health/` when Redis is down (stop Redis) <br> 3. `GET /health/` when DB is down (stop PostgreSQL) |
| **Pass Criteria** | Operational: HTTP 200 `{"status": "ok"}`; Redis down: HTTP 503 `{"status": "degraded", "checks": {"redis": "error:..."} }`; DB down: HTTP 503 |

---

### TC-NFR-002
| Field | Detail |
|-------|--------|
| **Title** | System recovers automatically after DB connection interruption |
| **Module** | Availability |
| **Type** | Functional |
| **Priority** | P2 |
| **Steps** | 1. Temporarily stop PostgreSQL for 30 seconds <br> 2. Assert health check returns degraded <br> 3. Restart PostgreSQL <br> 4. Assert health check returns OK within 60 seconds |
| **Pass Criteria** | System self-heals; no manual restart required |

---

## MODULE 15: UAT SCENARIOS

---

### TC-UAT-001
| Field | Detail |
|-------|--------|
| **Title** | ASHA worker completes full patient referral workflow in Telugu on low-end Android |
| **Role** | ASHA |
| **Device** | Android Go device (1 GB RAM), Chrome browser, 4G |
| **Language** | Telugu |
| **Priority** | P1 |
| **Steps** | 1. Open DHRS in Chrome; enter mobile number <br> 2. Receive OTP SMS in Telugu; enter OTP <br> 3. Confirm dashboard labels in Telugu <br> 4. Register new patient (Rajamma, Nalgonda) in Telugu form <br> 5. Use Facility Finder: enter mandal, select "ఛాతీ నొప్పి" (Chest Pain), urgency = Urgent <br> 6. View 3 results with distance, beds, stale indicator <br> 7. Select District Hospital Nalgonda <br> 8. Fill referral form; submit <br> 9. Receive referral ID <br> 10. Trigger SMS to patient <br> 11. Verify SMS received on test phone in bilingual format |
| **Acceptance Criteria** | Workflow completed in ≤ 5 minutes; all labels in Telugu; SMS received; referral ID visible |

---

### TC-UAT-002
| Field | Detail |
|-------|--------|
| **Title** | Medical Officer monitors and manages outgoing referrals |
| **Role** | MO |
| **Priority** | P1 |
| **Steps** | 1. Login as MO <br> 2. View dashboard: today's referrals count by status <br> 3. Click into an ACCEPTED referral <br> 4. View full clinical details <br> 5. Download and print referral PDF <br> 6. Cancel a CREATED referral with reason "Patient recovered" <br> 7. Verify notification sent to receiving facility |
| **Acceptance Criteria** | Dashboard shows correct counts; PDF printable with QR; cancel updates status; notification dispatched |

---

### TC-UAT-003
| Field | Detail |
|-------|--------|
| **Title** | Specialist handles incoming referrals sorted by urgency |
| **Role** | SPEC |
| **Priority** | P1 |
| **Steps** | 1. Login as SPEC at District Hospital <br> 2. View Incoming Referrals: Emergency referrals at top <br> 3. Click Emergency referral; review clinical details <br> 4. Acknowledge referral <br> 5. Accept referral; add note "Bed 14 allocated in Cardiology" <br> 6. After patient arrives (marked by Counter), record outcome: Admitted, Acute MI, Thrombolysis administered <br> 7. Verify referring MO notified |
| **Acceptance Criteria** | Urgency sorting correct; acknowledge → accept → outcome flow works; MO notified at each step |

---

### TC-UAT-004
| Field | Detail |
|-------|--------|
| **Title** | Counter/Reception marks patient arrived using referral ID or QR scan |
| **Role** | COUNTER |
| **Priority** | P1 |
| **Steps** | 1. Login as COUNTER at receiving facility <br> 2. Patient arrives with printed referral slip <br> 3. Scan QR code OR type referral ID in search box <br> 4. Referral details appear on screen <br> 5. Click "Patient Arrived" <br> 6. Confirm status changes to PATIENT_ARRIVED |
| **Acceptance Criteria** | Lookup by ID instant (< 2s); QR scan works; arrived status set; SPEC notified |

---

### TC-UAT-005
| Field | Detail |
|-------|--------|
| **Title** | Facility Data Administrator updates beds and manages specialty availability |
| **Role** | FDA |
| **Priority** | P1 |
| **Steps** | 1. Login as FDA at District Hospital <br> 2. Navigate to Bed Update screen <br> 3. Enter occupied beds: 145 (total 200) → available shows 55 <br> 4. Navigate to Specialty Management <br> 5. Mark Neurology unavailable: "Neurologist on leave until 15 July" <br> 6. Set restoration date <br> 7. Verify Finder no longer returns this facility for Neurology searches <br> 8. Upload facility update CSV (5 rows); verify success report |
| **Acceptance Criteria** | Bed update simple and fast; specialty unavailability immediate in Finder; import shows row-level results |

---

### TC-UAT-006
| Field | Detail |
|-------|--------|
| **Title** | District Health Officer views district analytics and acts on stale data alerts |
| **Role** | DHO |
| **Priority** | P1 |
| **Steps** | 1. Login as DHO <br> 2. View district dashboard: total referrals, outcome rate, pending referrals <br> 3. Identify facilities with red stale bed data indicator <br> 4. View top receiving facilities by referral volume <br> 5. Export monthly district report as PDF <br> 6. Verify report contains district-level summary |
| **Acceptance Criteria** | Dashboard loads < 5s; stale facilities highlighted in red; export PDF readable |

---

### TC-UAT-007
| Field | Detail |
|-------|--------|
| **Title** | ASHA worker creates referral offline and syncs when connectivity restored |
| **Role** | ASHA |
| **Device** | Mobile phone (flight mode simulation) |
| **Priority** | P1 |
| **Steps** | 1. Enable flight mode on phone <br> 2. Open DHRS — orange offline banner visible <br> 3. Navigate to Referral form (loads from cache) <br> 4. Fill complete referral form <br> 5. Submit — "Saved offline (TEMP-...)" message appears <br> 6. Disable flight mode <br> 7. Watch sync banner: "Submitting 1 offline referral..." <br> 8. Real referral ID appears: "TS-PHC-NLG-2026-XXXXXXXX" <br> 9. Referral visible in MO's list |
| **Acceptance Criteria** | Form functional offline; no data loss; real ID assigned; staff informed throughout |

---

### TC-UAT-008
| Field | Detail |
|-------|--------|
| **Title** | Language toggle between Telugu and English works seamlessly |
| **Role** | Any |
| **Priority** | P2 |
| **Steps** | 1. Login; default English <br> 2. Click language toggle "తెలుగు" <br> 3. All navigation items, form labels, buttons switch to Telugu immediately <br> 4. Navigate 3 pages; Telugu persists <br> 5. Click "English" toggle <br> 6. All labels switch back to English <br> 7. Logout; login again; Telugu still active |
| **Acceptance Criteria** | Toggle immediate (no page reload); preference persists after logout; all UI text translates |

---

## SUMMARY: COMPLETE TEST CASE INVENTORY

| Module | TC Range | Count |
|--------|----------|-------|
| Authentication | TC-AUTH-001 to TC-AUTH-014 | 14 |
| Facility Registry | TC-FAC-001 to TC-FAC-014 | 14 |
| Facility Finder | TC-FIND-001 to TC-FIND-013 | 13 |
| Patient | TC-PAT-001 to TC-PAT-009 | 9 |
| Referral | TC-REF-001 to TC-REF-019 | 19 |
| State Machine | TC-SM-001 to TC-SM-017 | 17 |
| SMS | TC-SMS-001 to TC-SMS-008 | 8 |
| Notifications | TC-NOT-001 to TC-NOT-007 | 7 |
| Ambulance | TC-AMB-001 to TC-AMB-007 | 7 |
| Offline / PWA | TC-PWA-001 to TC-PWA-007 | 7 |
| RBAC & Security | TC-SEC-001 to TC-SEC-017 | 17 |
| Analytics | TC-ANA-001 to TC-ANA-006 | 6 |
| Administration | TC-ADM-001 to TC-ADM-009 | 9 |
| Performance | TC-PERF-001 to TC-PERF-006 | 6 |
| Accessibility | TC-ACC-001 to TC-ACC-006 | 6 |
| Availability | TC-NFR-001 to TC-NFR-002 | 2 |
| UAT | TC-UAT-001 to TC-UAT-008 | 8 |
| **Total** | | **175** |

---

## TRACEABILITY MATRIX

| SRS Requirement | Test Case(s) | Coverage |
|----------------|-------------|---------|
| SRS-AUTH-01 (OTP request) | TC-AUTH-001, TC-AUTH-002, TC-AUTH-003 | ✓ |
| SRS-AUTH-02 (OTP verify) | TC-AUTH-004 | ✓ |
| SRS-AUTH-03 (Session) | TC-AUTH-004, TC-AUTH-009 | ✓ |
| SRS-AUTH-04 (OTP attempts/expiry) | TC-AUTH-005, TC-AUTH-006, TC-AUTH-007 | ✓ |
| SRS-AUTH-05 (Rate limiting) | TC-AUTH-008 | ✓ |
| SRS-AUTH-06 (Logout) | TC-AUTH-010 | ✓ |
| SRS-AUTH-07 (RBAC) | TC-SEC-001, TC-SEC-002, TC-SEC-003 | ✓ |
| SRS-FAC-01 (Create facility) | TC-FAC-001, TC-FAC-002, TC-FAC-003 | ✓ |
| SRS-FAC-05 (Bulk import) | TC-FAC-004, TC-FAC-005, TC-FAC-006, TC-FAC-007, TC-FAC-008 | ✓ |
| SRS-BED-01 (Bed update) | TC-FAC-009, TC-FAC-010 | ✓ |
| SRS-BED-02 (Bed validation) | TC-FAC-011, TC-FAC-012 | ✓ |
| SRS-BED-04 (Stale thresholds) | TC-FAC-014 | ✓ |
| SRS-SPEC-02 (Specialty unavailable) | TC-FAC-013 | ✓ |
| SRS-FIND-01 (Condition → specialty) | TC-FIND-001, TC-FIND-008 | ✓ |
| SRS-FIND-02 (No mapping) | TC-FIND-009 | ✓ |
| SRS-FIND-03 (ICD-10) | TC-FIND-008 | ✓ |
| SRS-FIND-05 (Tier filter) | TC-FIND-001, TC-FIND-002, TC-FIND-003 | ✓ |
| SRS-FIND-06 (Ranking) | TC-FIND-001, TC-FIND-010, TC-FIND-011 | ✓ |
| SRS-FIND-07 (Bed filter) | TC-FIND-005, TC-FIND-006 | ✓ |
| SRS-FIND-08 (Max results) | TC-FIND-007 | ✓ |
| SRS-FIND-09 (District expansion) | TC-FIND-004 | ✓ |
| SRS-FIND-10 (Stale warning) | TC-FIND-005, TC-FIND-013 | ✓ |
| SRS-FIND-12 (Override reason) | TC-FIND-012, TC-REF-011 | ✓ |
| SRS-PAT-01 (Registration) | TC-PAT-001, TC-PAT-005 | ✓ |
| SRS-PAT-02 (Duplicate) | TC-PAT-002 | ✓ |
| SRS-PAT-03 (Search) | TC-PAT-003, TC-PAT-004 | ✓ |
| SRS-REF-01 (Create referral) | TC-REF-001, TC-REF-004, TC-REF-005, TC-REF-006, TC-REF-007 | ✓ |
| SRS-REF-02 (Referral ID) | TC-REF-002, TC-REF-003 | ✓ |
| SRS-REF-06 (PDF + QR) | TC-REF-008, TC-REF-009, TC-REF-010 | ✓ |
| SRS-REF-09 (Cancel) | TC-SM-004, TC-SM-005 | ✓ |
| SRS-REF-10 (Auto-expiry) | TC-SM-014 | ✓ |
| State machine — all transitions | TC-SM-001 to TC-SM-017 | ✓ |
| SRS-SMS-01 (SMS trigger) | TC-SMS-001, TC-SMS-004 | ✓ |
| SRS-SMS-03 (Bilingual) | TC-SMS-002 | ✓ |
| SRS-INT-SMS-04 (Retry) | TC-SMS-005, TC-SMS-006 | ✓ |
| SRS-NOT-01 (New referral notif.) | TC-NOT-001 | ✓ |
| SRS-NOT-02 (Accept/defer notif.) | TC-NOT-002 | ✓ |
| SRS-NOT-04 (Escalation) | TC-NOT-005, TC-NOT-006 | ✓ |
| SRS-NOT-05 (Stale digest) | TC-NOT-007 | ✓ |
| SRS-INT-AMB-01 (108 dispatch) | TC-AMB-001, TC-AMB-002 | ✓ |
| SRS-INT-AMB-03 (108 webhook) | TC-AMB-003 | ✓ |
| SRS-INT-AMB-04 (HMAC security) | TC-AMB-004, TC-AMB-005 | ✓ |
| SRS-NFR-OFF01 (Service worker) | TC-PWA-001 | ✓ |
| SRS-NFR-OFF02 (Offline form) | TC-PWA-002, TC-PWA-003 | ✓ |
| SRS-NFR-OFF03 (Queue) | TC-REF-012, TC-REF-014, TC-PWA-005 | ✓ |
| SRS-NFR-OFF04 (Queue persistence) | TC-REF-013, TC-PWA-004 | ✓ |
| SRS-NFR-OFF05 (Auto-sync) | TC-PWA-005 | ✓ |
| SRS-NFR-OFF06 (Offline banner) | TC-PWA-003 | ✓ |
| SRS-NFR-SEC02 (Security headers) | TC-SEC-010 | ✓ |
| SRS-NFR-SEC04 (Aadhaar encryption) | TC-PAT-001, TC-PAT-006 | ✓ |
| SRS-NFR-SEC05 (Session timeout) | TC-AUTH-009, TC-SEC-016 | ✓ |
| SRS-NFR-SEC06 (File upload) | TC-REF-016, TC-REF-017, TC-REF-018, TC-SEC-013, TC-SEC-014 | ✓ |
| SRS-NFR-SEC07 (CSRF) | TC-SEC-009 | ✓ |
| SRS-NFR-SEC08 (IDOR) | TC-SEC-004, TC-REF-019 | ✓ |
| SRS-NFR-SEC09 (No PII in URLs) | TC-SEC-012 | ✓ |
| SRS-NFR-DP01 (Mobile not plaintext) | TC-PAT-009, TC-SMS-003 | ✓ |
| SRS-NFR-DP02 (Aadhaar not logged) | TC-SEC-011 | ✓ |
| SRS-NFR-P01 (Finder perf.) | TC-PERF-001, TC-PERF-003 | ✓ |
| SRS-NFR-P02 (Create perf.) | TC-PERF-002 | ✓ |
| SRS-NFR-P03 (Page load 3G) | TC-PERF-006 | ✓ |
| SRS-NFR-S01 (500 users) | TC-PERF-004 | ✓ |
| SRS-NFR-A01 (99.5% uptime) | TC-NFR-001, TC-NFR-002 | ✓ |
| SRS-NFR-UX06 (WCAG 2.1 AA) | TC-ACC-001 | ✓ |
| SRS-NFR-UX07 (Keyboard nav) | TC-ACC-003 | ✓ |
| SRS-NFR-UX08 (Touch targets) | TC-ACC-005 | ✓ |
| SRS-NFR-L01 (Telugu support) | TC-SMS-002, TC-REF-010 | ✓ |
| SRS-NFR-L02 (Telugu rendering) | TC-ACC-002 | ✓ |
| SRS-NFR-L04 (Language persist) | TC-ACC-006, TC-UAT-008 | ✓ |
| SRS-ADM-01 (Audit log) | TC-ADM-001, TC-ADM-002, TC-ADM-003 | ✓ |
| SRS-ADM-03 (System config) | TC-ADM-004, TC-ADM-005 | ✓ |
| SRS-ANA-01 (Facility analytics) | TC-ANA-001 | ✓ |
| SRS-ANA-02 (District analytics) | TC-ANA-002, TC-ANA-003 | ✓ |
| SRS-ANA-03 (Urgency sort) | TC-ANA-005 | ✓ |
| UAT — all roles | TC-UAT-001 to TC-UAT-008 | ✓ |

---

## APPENDIX: DEFECT REPORT TEMPLATE

```
Defect ID      : BUG-DHRS-XXXX
Title          : [Short description]
Module         : [Authentication / Facility Finder / Referral / ...]
TC Reference   : TC-XXX-NNN
Severity       : S1 / S2 / S3 / S4
Priority       : P1 / P2 / P3
Environment    : DEV / TEST / STAGING / UAT
Build/Version  : [Git commit hash or sprint tag]
Reported By    : [Name]
Reported Date  : YYYY-MM-DD
Assigned To    : [Developer name]

STEPS TO REPRODUCE:
1. [Step 1]
2. [Step 2]
3. [Step 3]

ACTUAL RESULT:
[What actually happened — include HTTP status, error message, screenshot]

EXPECTED RESULT:
[What should have happened per test case]

TEST DATA:
[Exact data used — role, mobile, facility, referral ID, etc.]

EVIDENCE:
- Screenshot: [link or attachment]
- API response body: [paste]
- DB query result: [paste]
- Log snippet: [paste]

NOTES:
[Any additional context: browser version, network condition, workaround if any]
```

---

*End of Test Cases Document — Part 3 of 3*

*Total test cases across all 3 parts: 175*
*Files: Test_Cases_DHRS_Part1.md | Test_Cases_DHRS_Part2.md | Test_Cases_DHRS_Part3.md*
