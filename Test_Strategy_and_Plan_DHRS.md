# Test Strategy and Test Plan
## Digital Hospital Referral System (DHRS)

**Document Version:** 1.0
**Date:** 2026-06-29
**Status:** Draft for Review
**Parent Documents:** BRD v1.2 · FRD v1.0 · SRS v1.0 · SDD v1.0 · LLD v1.0

---

## Table of Contents

**PART A — TEST STRATEGY**

1. [Introduction](#1-introduction)
2. [Test Objectives](#2-test-objectives)
3. [Scope of Testing](#3-scope-of-testing)
4. [Test Levels](#4-test-levels)
5. [Test Types](#5-test-types)
6. [Test Environment Strategy](#6-test-environment-strategy)
7. [Test Data Strategy](#7-test-data-strategy)
8. [Defect Management](#8-defect-management)
9. [Entry and Exit Criteria](#9-entry-and-exit-criteria)
10. [Risks and Mitigations](#10-risks-and-mitigations)

**PART B — TEST PLAN**

11. [Test Schedule and Effort Estimates](#11-test-schedule-and-effort-estimates)
12. [Test Cases: Authentication Module](#12-test-cases-authentication-module)
13. [Test Cases: Facility Registry Module](#13-test-cases-facility-registry-module)
14. [Test Cases: Facility Finder Engine](#14-test-cases-facility-finder-engine)
15. [Test Cases: Patient Module](#15-test-cases-patient-module)
16. [Test Cases: Referral Module](#16-test-cases-referral-module)
17. [Test Cases: Referral State Machine](#17-test-cases-referral-state-machine)
18. [Test Cases: SMS Module](#18-test-cases-sms-module)
19. [Test Cases: Notifications Module](#19-test-cases-notifications-module)
20. [Test Cases: Ambulance Integration](#20-test-cases-ambulance-integration)
21. [Test Cases: Offline / PWA](#21-test-cases-offline--pwa)
22. [Test Cases: RBAC and Security](#22-test-cases-rbac-and-security)
23. [Test Cases: Analytics and Dashboards](#23-test-cases-analytics-and-dashboards)
24. [Test Cases: Administration Module](#24-test-cases-administration-module)
25. [Non-Functional Test Cases](#25-non-functional-test-cases)
26. [User Acceptance Testing (UAT) Scenarios](#26-user-acceptance-testing-uat-scenarios)
27. [Traceability Matrix](#27-traceability-matrix)

---

# PART A — TEST STRATEGY

---

## 1. Introduction

### 1.1 Purpose

This document defines the complete test strategy and test plan for the Digital Hospital Referral System (DHRS) Phase 1. It establishes what will be tested, how it will be tested, who will test it, and what constitutes acceptable quality before production deployment.

### 1.2 System Under Test

The DHRS is a web-based application for government healthcare staff in Telangana. Its core features are:

- **Facility Finder:** Recommendation engine that finds the best receiving facility based on patient condition, distance, bed availability, and specialty
- **Referral Lifecycle:** Digital referral creation, tracking, and outcome recording
- **Patient Registration:** Patient records with secure storage of Aadhaar and mobile data
- **Bed Data Management:** Manual and bulk-import entry of facility bed availability
- **Bilingual Interface:** Telugu + English across all screens and patient SMS
- **Offline Capability:** PWA with IndexedDB queue for use in low-connectivity rural areas
- **Integrations:** SMS gateway (TRAI DLT), 108 Ambulance API, eSanjeevani deep link

### 1.3 Standards Referenced

| Standard | Application |
|----------|-------------|
| IEEE 829 | Test documentation structure |
| OWASP ASVS 4.0 | Security test requirements |
| GIGW 2.0 | Government India web accessibility guidelines |
| WCAG 2.1 AA | Web Content Accessibility Guidelines |
| ISO/IEC 25010 | Software quality characteristics |

---

## 2. Test Objectives

| Objective | Metric |
|-----------|--------|
| Verify all functional requirements in SRS are correctly implemented | 100% SRS requirements covered by at least one test case |
| Validate the Facility Finder returns correct, ranked results | Algorithm correctness tests pass for all 8 defined scenarios |
| Confirm referral state machine allows only valid transitions | All 45 state transition test cases pass |
| Ensure patient PII (Aadhaar, mobile) is protected | All OWASP ASVS Level 2 security tests pass |
| Validate offline referral queue submits correctly on reconnection | Offline sync test suite passes with < 1% data loss |
| Confirm bilingual output (Telugu + English) is accurate in SMS and UI | Bilingual test cases pass; native speaker review completed |
| Verify RBAC: each role can only access permitted actions | All 160 role-permission test cases pass with zero over-privilege |
| Validate performance under concurrent load | p95 response time ≤ 3s for Facility Finder under 200 concurrent users |
| Confirm integration with SMS gateway, 108 API, eSanjeevani | All integration smoke tests pass in staging |
| Ensure GIGW 2.0 and WCAG 2.1 AA accessibility compliance | No WCAG Level A or AA failures; screen reader navigation verified |

---

## 3. Scope of Testing

### 3.1 In Scope

| Area | What is Tested |
|------|----------------|
| Authentication | OTP request, OTP verify, session management, rate limiting, logout |
| Facility Finder | Algorithm accuracy, distance ranking, specialty mapping, district expansion, stale data warnings |
| Patient Management | Registration, duplicate detection, search, Aadhaar encryption |
| Referral Creation | Form validation, ID generation, offline creation, PDF generation |
| Referral Lifecycle | All status transitions, escalation triggers, cancellation, expiry |
| Bed Data Management | Manual update, bulk import validation, stale threshold warnings |
| Patient SMS | Trigger, bilingual content, DLT template compliance |
| Notifications | In-app notification creation, unread count, mark read |
| 108 Ambulance | Dispatch request, webhook callback processing |
| eSanjeevani | Deep link construction, session handoff |
| Offline PWA | Service worker caching, IndexedDB queue, auto-sync on reconnect |
| RBAC | All 8 roles × all actions; facility scoping; district scoping |
| Security | OTP brute force, session fixation, XSS, CSRF, SQL injection, IDOR, file upload |
| Performance | Load testing, stress testing, Facility Finder latency |
| Accessibility | WCAG 2.1 AA, Telugu rendering, keyboard navigation |
| API | All REST endpoints; request validation; error responses |
| Analytics | Dashboard queries, data accuracy, report export |
| Audit Logging | Log entries created for all mutating actions |
| Bulk Import | Valid/invalid CSV/Excel handling, error reporting |

### 3.2 Out of Scope (Phase 1)

- Aadhaar eKYC authentication (Phase 2)
- Employee ID + OTP login (Phase 2)
- ABDM / ABHA health record integration (Phase 3)
- FHIR R4 API endpoints (Phase 3)
- Native mobile application (not in scope)
- Patient-facing portal (not in scope)
- Private hospital integration (not in scope)
- HMIS bed database feed (Phase 3)

---

## 4. Test Levels

### 4.1 Unit Testing

- **Who:** Developers
- **When:** During development (TDD approach encouraged)
- **Tool:** pytest + pytest-django
- **Coverage target:** 80% line coverage minimum; 100% for critical paths (state machine, Finder algorithm, OTP service, encryption)
- **Scope:** Individual functions, service methods, model methods, utility functions
- **Mocking:** External services (SMS gateway, 108 API, object store) mocked; database real (test DB)

### 4.2 Integration Testing

- **Who:** Developers + QA
- **When:** After unit test suite passes
- **Tool:** pytest-django with real PostgreSQL + PostGIS; Redis; Celery in eager mode
- **Scope:** Module-to-module interactions; DB queries; Celery task execution; file upload pipeline
- **No mocks:** All internal components use real instances; only external APIs mocked

### 4.3 System Testing

- **Who:** QA Team
- **When:** After integration test suite passes; deployed to Test environment
- **Tool:** Selenium / Playwright for UI; requests + pytest for API; Locust for load
- **Scope:** End-to-end feature flows; bilingual UI; PWA offline; all roles

### 4.4 User Acceptance Testing (UAT)

- **Who:** Dept. of Health representatives; actual ASHA workers, MOs, Specialists, DHOs
- **When:** After system testing sign-off
- **Environment:** UAT environment with production-equivalent data (anonymised)
- **Scope:** Role-specific workflows; real mobile devices (including low-end Android); Telugu language
- **Acceptance:** UAT sign-off from at least one representative of each role

### 4.5 Regression Testing

- **When:** After every code change to develop/main branch
- **Automation:** Unit + integration tests run in CI on every push; core UI smoke tests run nightly
- **Scope:** Full unit and integration suite; subset of critical UI flows (login, finder, referral create)

---

## 5. Test Types

### 5.1 Functional Testing

Verifies that every feature works as specified in FRD and SRS. Includes positive tests (happy path), negative tests (invalid input), boundary tests, and edge cases. Covered in Sections 12–24.

### 5.2 Security Testing

| Test Type | Tool | Coverage |
|-----------|------|----------|
| OWASP Top 10 | OWASP ZAP (automated scan) + manual | XSS, SQL injection, CSRF, IDOR, broken auth |
| OTP brute force | Custom pytest suite | Rate limiting, lockout |
| Session management | Manual + OWASP ZAP | Fixation, hijacking, expiry |
| File upload security | Manual | MIME spoofing, malicious file |
| Aadhaar encryption | Unit tests + manual | Encryption correctness; no plaintext in DB/logs |
| No PII in URLs | Automated URL scan | All URLs examined |
| No PII in logs | Log inspection | Log files scanned for Aadhaar, mobile number patterns |
| CSP headers | OWASP ZAP | All headers present and correct |
| HMAC webhook | Unit test | 108 ambulance callback signature verification |

### 5.3 Performance Testing

| Test | Tool | Acceptance Threshold |
|------|------|---------------------|
| Facility Finder response time | Locust | p95 ≤ 3s at 200 concurrent users |
| Referral creation response time | Locust | p95 ≤ 2s at 200 concurrent users |
| Page load (dashboard) | Lighthouse | First Contentful Paint ≤ 3s on 3G |
| SMS dispatch latency | Celery task monitoring | SMS queued within 2s of trigger |
| PDF generation time | Custom timer | PDF ready within 10s of referral creation |
| Bulk import (1000 rows) | Manual timing | Completes within 60s |
| Concurrent login (OTP) | Locust | 100 concurrent OTP verifications ≤ 2s p95 |
| DB query time (Finder) | Django Debug Toolbar / EXPLAIN ANALYZE | Single finder query ≤ 500ms |

### 5.4 Accessibility Testing

| Test | Tool | Standard |
|------|------|----------|
| Automated scan | axe-core (Playwright integration) | WCAG 2.1 AA |
| Keyboard navigation | Manual | All interactive elements reachable by Tab |
| Screen reader | NVDA (Windows) + TalkBack (Android) | All content announced correctly |
| Telugu font rendering | Visual inspection on Android Chrome | Noto Sans Telugu displays correctly |
| Colour contrast | axe-core | Minimum 4.5:1 ratio for text |
| Touch target size | Manual on Android | Minimum 44×44px |
| Low-end device | Manual on Android Go device | UI usable on 1 GB RAM device |

### 5.5 Offline / PWA Testing

- Service worker registration and activation
- Static asset caching on first load
- Referral form available offline (navigated to while online, then offline)
- Patient name search offline (from IndexedDB cache)
- Offline referral creation stores in IndexedDB
- Auto-sync fires on 'online' event
- Offline banner appears and disappears correctly
- Background Sync API processes queue even after browser restart

### 5.6 Localisation Testing

- All UI labels correctly translated to Telugu
- Telugu text renders without truncation or overlap at all breakpoints
- Patient SMS content is bilingual (Telugu + English)
- Language toggle persists across sessions
- Date formats consistent (DD/MM/YYYY for Telugu-language mode)
- Numbers display in Western Arabic numerals (0–9) in both languages

### 5.7 Regression Testing

Automated regression suite runs on every CI push. Covers:
- Login and logout flow
- Facility Finder with known dataset
- Referral creation
- Referral status transitions
- SMS trigger
- Bed data update
- Notification creation

---

## 6. Test Environment Strategy

### 6.1 Environment Matrix

| Environment | Purpose | Data | Integrations | Access |
|-------------|---------|------|--------------|--------|
| **DEV** | Developer unit/integration testing | Seeded test data; anonymised fixtures | All mocked | Dev team only |
| **TEST** | QA system testing | Full seeded dataset; all 33 districts; 300+ facilities | SMS: test gateway (no real SMS); 108: stub; eSanjeevani: stub | QA team |
| **STAGING** | Pre-production validation; integration smoke tests | Production clone (anonymised) | Real SMS gateway (test numbers only); real 108 sandbox; real eSanjeevani sandbox | QA + Product owners |
| **UAT** | User acceptance; government stakeholder review | Anonymised production-equivalent | Real SMS to test mobile numbers; 108 sandbox | Selected DoH staff; QA |
| **PRODUCTION** | Live system | Real data | All real integrations | Healthcare staff |

### 6.2 Test Environment Setup

```bash
# DEV / TEST environment setup

# 1. Start all containers
docker-compose -f docker-compose.test.yml up -d

# 2. Run migrations
docker-compose exec web python manage.py migrate --settings=dhrs.settings.test

# 3. Load test fixtures
docker-compose exec web python manage.py loaddata \
    fixtures/districts.json \
    fixtures/mandal_centroids.json \
    fixtures/facilities_test.json \
    fixtures/specialties.json \
    fixtures/condition_specialty_map.json \
    fixtures/neighbouring_districts.json \
    fixtures/users_test.json

# 4. Seed bed availability data
docker-compose exec web python manage.py seed_availability --days=7

# 5. Verify
docker-compose exec web python manage.py check
curl http://localhost:8000/health/
```

### 6.3 Test Stubs and Mocks

| External System | Test Double Type | Implementation |
|----------------|-----------------|----------------|
| SMS Gateway | HTTP stub (responses library in unit tests; WireMock in integration) | Returns `{"status": "success", "message_id": "TEST-001"}` |
| 108 Ambulance API | HTTP stub | Returns `{"dispatch_id": "108-TEST-001"}` |
| 108 Webhook | Django test client POST to webhook endpoint | Signed with test HMAC secret |
| NIC Object Store | Local MinIO container in TEST env | S3-compatible; same boto3 code |
| eSanjeevani | No HTTP call; deep link URL assertion only | Verified URL pattern in response |

---

## 7. Test Data Strategy

### 7.1 Master Test Data Set

The following reference data must be loaded in all test environments:

**Facilities (minimum for testing):**

| Code | Name | Tier | District | Total Beds | GPS (lat, lon) |
|------|------|------|----------|-----------|----------------|
| SC-KMR-001 | Sub-Center Kamareddy | SC | Kamareddy | 0 | 18.3165, 78.3404 |
| PHC-NLG-001 | PHC Nalgonda | PHC | Nalgonda | 6 | 17.0504, 79.2675 |
| CHC-SNG-001 | CHC Sangareddy | CHC | Sangareddy | 30 | 17.6238, 78.0866 |
| AH-KRM-001 | Area Hospital Karimnagar | AH | Karimnagar | 100 | 18.4386, 79.1288 |
| DH-NLG-001 | District Hospital Nalgonda | DH | Nalgonda | 200 | 17.0581, 79.2685 |
| TH-HYD-001 | Gandhi Medical College TH | TH | Hyderabad | 800 | 17.4435, 78.4534 |
| DH-KMR-001 | District Hospital Kamareddy | DH | Kamareddy | 150 | 18.3210, 78.3380 |
| DH-SNG-001 | District Hospital Sangareddy | DH | Sangareddy | 180 | 17.6200, 78.0820 |

**Specialties (minimum):**
Cardiology, General Surgery, Orthopedics, Obstetrics & Gynecology, Pediatrics, Neurology, Ophthalmology, ENT, Psychiatry, General Medicine

**Test Users (one per role):**

| Name | Role | Mobile (test) | Facility |
|------|------|--------------|----------|
| Anitha Reddy | ASHA | 9000000001 | PHC-NLG-001 |
| Dr. Ravi Kumar | MO | 9000000002 | PHC-NLG-001 |
| Dr. Sunitha Rao | SPEC | 9000000003 | DH-NLG-001 |
| Mahesh Goud | COUNTER | 9000000004 | DH-NLG-001 |
| Laxmi Prasad | FDA | 9000000005 | DH-NLG-001 |
| Dr. Kishore Yadav | SUPT | 9000000006 | DH-NLG-001 |
| Dr. Padma Lakshmi | DHO | 9000000007 | — (District: Nalgonda) |
| Venkat Rao | SADMIN | 9000000008 | — |

**Test Patients:**

| Name | Mobile | Mandal | District | Notes |
|------|--------|--------|----------|-------|
| Rajamma Devi | 8000000001 | Nalgonda | Nalgonda | Standard test patient |
| Lakshmi Bai | 8000000002 | Devarkonda | Nalgonda | For duplicate mobile test |
| Srinivas Rao | 8000000003 | Husnabad | Karimnagar | Out-of-district patient |
| Infant Patient | 8000000004 | Nalgonda | Nalgonda | DOB = today (age 0) |

### 7.2 Data Privacy Rules for Test Data

- Real patient names, Aadhaar numbers, or mobile numbers must NEVER appear in test fixtures
- All test mobile numbers use the 9000000xxx / 8000000xxx range (not real Indian numbers)
- Test Aadhaar numbers use the format 0000-0000-XXXX (invalid Aadhaar prefix)
- Test environments must have `SEND_REAL_SMS = False` flag enforced in settings
- Test PDFs must include a "TEST — NOT FOR USE" watermark

### 7.3 Bed Availability Test States

| Facility | Scenario | Occupied Beds | Available | Last Updated | Expected Stale Level |
|----------|---------|--------------|-----------|-------------|---------------------|
| DH-NLG-001 | Fresh data | 120 | 80 | now - 1h | GREEN |
| DH-KMR-001 | Yellow stale | 80 | 70 | now - 18h | YELLOW |
| DH-SNG-001 | Orange stale | 100 | 80 | now - 30h | ORANGE |
| AH-KRM-001 | Red stale | 60 | 40 | now - 50h | RED |
| CHC-SNG-001 | No data ever | — | — | NULL | RED |
| PHC-NLG-001 | Full capacity | 6 | 0 | now - 1h | GREEN (but at capacity) |

---

## 8. Defect Management

### 8.1 Defect Severity Levels

| Severity | Definition | Resolution SLA |
|----------|-----------|---------------|
| **S1 — Critical** | System crash; data loss; security breach; complete feature unavailable | Fix within 24h; hotfix to all envs |
| **S2 — High** | Core workflow broken (Finder returns wrong results; referral cannot be created; OTP fails); data corruption | Fix within 3 business days |
| **S3 — Medium** | Non-core feature broken; incorrect data displayed; bilingual text wrong; notification not sent | Fix within 1 sprint |
| **S4 — Low** | Cosmetic issue; minor wording; non-critical performance | Fix in backlog; next release |

### 8.2 Defect Priority

| Priority | Definition |
|----------|-----------|
| **P1** | Must fix before release; blocks go-live |
| **P2** | Should fix before release; workaround exists |
| **P3** | Nice to fix; does not block release |

### 8.3 Defect Lifecycle

```
NEW → ASSIGNED → IN_PROGRESS → FIXED → IN_TEST → VERIFIED → CLOSED
                                  ↓
                              REJECTED (not a bug / won't fix)
                                  ↓
                              DEFERRED (future release)
```

### 8.4 Release Criteria by Severity

| Severity | Open Count Allowed at Release |
|----------|------------------------------|
| S1 | 0 |
| S2 | 0 |
| S3 | ≤ 3 (with written risk acceptance from DoH) |
| S4 | No limit |

---

## 9. Entry and Exit Criteria

### 9.1 Entry Criteria (Start Testing)

| Level | Entry Criteria |
|-------|---------------|
| Unit Testing | Code compiles; PR raised; developer self-testing done |
| Integration Testing | Unit test suite passes (≥80% coverage); feature deployed to DEV |
| System Testing | Integration tests pass; feature deployed to TEST environment; test data seeded |
| UAT | System tests pass; all S1/S2 defects closed; DoH stakeholder sign-off on scope |

### 9.2 Exit Criteria (End Testing)

| Level | Exit Criteria |
|-------|--------------|
| Unit Testing | ≥80% line coverage; 100% for critical modules; all tests pass |
| Integration Testing | All integration test cases pass; no S1/S2 defects |
| System Testing | ≥95% test cases passed; 0 S1, 0 S2 open defects |
| UAT | UAT sign-off from DoH; all role representatives completed their scenarios |
| Performance | All thresholds in Section 5.3 met |
| Security | 0 Critical, 0 High findings from OWASP ZAP; all OWASP ASVS Level 2 checks pass |

---

## 10. Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| SMS gateway test environment unavailable | Medium | High | Use `responses` library stub for system testing; reserve real gateway for staging only |
| 108 Ambulance API sandbox unreliable | High | Medium | Implement and test with WireMock stub; note that 108 integration requires separate go-live checklist |
| Telugu font rendering issues on low-end Android | Medium | High | Test on real Android Go device (1 GB RAM) with Chrome; include font rendering test in UAT checklist |
| Real patient data accidentally used in test | Low | Critical | Enforce `SEND_REAL_SMS = False` flag; automated scan of fixtures for Aadhaar patterns |
| PostGIS geospatial queries return unexpected results | Medium | High | Validate mandal centroid data against Telangana GIS portal before testing; add distance assertion tests |
| Offline sync data loss on network oscillation | Medium | High | Stress-test Background Sync with rapid on/off network toggling; test on real mobile with flight mode |
| NIC MeghRaj object store latency affecting PDF download | Medium | Medium | Test with MinIO locally; measure pre-signed URL generation time; add timeout handling |
| OTP delivery failures to test mobiles | Medium | Medium | Use a fixed bypass OTP (`999999`) for DEV/TEST environments only, disabled in production |

---

# PART B — TEST PLAN

---

## 11. Test Schedule and Effort Estimates

### 11.1 Test Phase Timeline

| Phase | Duration | Parallel with |
|-------|---------|---------------|
| Test preparation (fixtures, stubs, test data setup) | 1 week | Sprint 1 development |
| Unit testing (dev-driven, ongoing) | Sprints 1–4 | Active development |
| Integration testing | Sprints 2–4 (1 week after each sprint) | Next sprint development |
| System testing | 2 weeks (after all sprints complete) | Bug fixing sprint |
| Security testing | 1 week (concurrent with system testing) | Bug fixing sprint |
| Performance testing | 3 days | Bug fixing sprint |
| Accessibility testing | 2 days | Bug fixing sprint |
| UAT | 2 weeks | Production readiness activities |
| Regression (automated, ongoing) | Every CI push | All phases |

### 11.2 Effort Estimates

| Activity | Effort (person-days) |
|----------|---------------------|
| Test case writing and review | 10 |
| Test data and fixture preparation | 5 |
| Unit test development (embedded in dev) | 20 |
| Integration test development | 10 |
| System testing execution | 15 |
| Security testing | 5 |
| Performance testing | 4 |
| Accessibility testing | 3 |
| UAT facilitation and sign-off | 10 |
| Defect retesting | 8 |
| **Total** | **90** |

---

## 12. Test Cases: Authentication Module

### TC-AUTH-001: Successful OTP Request and Verification

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-001 |
| **Title** | Registered user can request OTP and successfully log in |
| **SRS Ref** | SRS-AUTH-01, SRS-AUTH-02, SRS-AUTH-03 |
| **Priority** | P1 |
| **Preconditions** | User with mobile 9000000002 exists and is active |
| **Test Steps** | 1. POST `/api/v1/auth/otp/request/` with `{"mobile": "9000000002"}` <br> 2. Assert response 200 with `"otp_sent": true` <br> 3. Retrieve OTP from Redis test key or DEV bypass OTP (999999) <br> 4. POST `/api/v1/auth/otp/verify/` with `{"mobile": "9000000002", "otp": "999999"}` <br> 5. Assert response 200 with user object and role `MO` <br> 6. Assert `Set-Cookie: sessionid` in response headers with `HttpOnly; Secure; SameSite=Strict` |
| **Expected Result** | Session created; user data returned with correct role and facility |
| **Pass Criteria** | HTTP 200; correct user data; session cookie attributes correct |

---

### TC-AUTH-002: OTP Request for Unregistered Mobile

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-002 |
| **SRS Ref** | SRS-AUTH-01 |
| **Priority** | P1 |
| **Preconditions** | Mobile 9999999999 is NOT in dhrs_user table |
| **Test Steps** | 1. POST `/api/v1/auth/otp/request/` with `{"mobile": "9999999999"}` <br> 2. Assert response 200 (same as registered — prevents enumeration) <br> 3. Assert NO SMS was dispatched (check SMSLog table) |
| **Expected Result** | Returns 200 but no SMS sent; prevents mobile number enumeration |
| **Pass Criteria** | HTTP 200; SMSLog count unchanged |

---

### TC-AUTH-003: OTP Rate Limiting

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-003 |
| **SRS Ref** | SRS-AUTH-05 |
| **Priority** | P1 |
| **Preconditions** | User 9000000002 exists; Redis rate limit key cleared |
| **Test Steps** | 1. POST OTP request 5 times (up to rate limit) <br> 2. Assert first 5 return 200 <br> 3. POST OTP request a 6th time <br> 4. Assert response 429 with error code `OTP_RATE_LIMIT` |
| **Expected Result** | 6th request blocked with 429 |
| **Pass Criteria** | HTTP 429 on 6th attempt; error code `OTP_RATE_LIMIT` |

---

### TC-AUTH-004: OTP Brute Force Lockout

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-004 |
| **SRS Ref** | SRS-AUTH-04 |
| **Priority** | P1 |
| **Test Steps** | 1. Request OTP for 9000000002 <br> 2. POST verify with wrong OTP 3 times <br> 3. Assert 3rd attempt returns error with `OTP_LOCKED` <br> 4. Request new OTP <br> 5. POST verify with correct OTP <br> 6. Assert login succeeds (new OTP invalidated the locked one) |
| **Expected Result** | 3 wrong attempts locks; new OTP request resets |
| **Pass Criteria** | 3rd wrong attempt → `OTP_LOCKED`; new OTP → login succeeds |

---

### TC-AUTH-005: OTP Expiry

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-005 |
| **SRS Ref** | SRS-AUTH-04 |
| **Priority** | P2 |
| **Test Steps** | 1. Request OTP <br> 2. Manipulate Redis TTL to expire the OTP key (or wait 5 min in staging) <br> 3. POST verify with the original OTP <br> 4. Assert response 401 with `OTP_EXPIRED` |
| **Pass Criteria** | HTTP 401; error code `OTP_EXPIRED` |

---

### TC-AUTH-006: Session Expiry After Inactivity

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-006 |
| **SRS Ref** | SRS-NFR-SEC05 |
| **Priority** | P1 |
| **Test Steps** | 1. Login successfully <br> 2. Set session TTL to 2s in test config <br> 3. Wait 3s <br> 4. GET any authenticated endpoint <br> 5. Assert redirect to login page |
| **Pass Criteria** | Expired session redirects to `/login/?next=...` |

---

### TC-AUTH-007: Inactive User Cannot Login

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-007 |
| **SRS Ref** | SRS-AUTH-01 |
| **Priority** | P1 |
| **Preconditions** | User 9000000099 exists but `is_active = False` |
| **Test Steps** | 1. Request OTP for 9000000099 <br> 2. Assert no OTP stored in Redis <br> 3. POST verify — assert no session created |
| **Pass Criteria** | No OTP stored; no session; response identical to unregistered mobile |

---

### TC-AUTH-008: Logout Invalidates Session

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-008 |
| **SRS Ref** | SRS-AUTH-06 |
| **Priority** | P1 |
| **Test Steps** | 1. Login; note session cookie value <br> 2. POST `/api/v1/auth/logout/` <br> 3. Assert 302 redirect to login page <br> 4. GET `/dashboard/` with old session cookie <br> 5. Assert redirect to login |
| **Pass Criteria** | Old session cookie rejected after logout |

---

### TC-AUTH-009: Non-Digit Mobile Number Rejected

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AUTH-009 |
| **SRS Ref** | Input validation |
| **Priority** | P2 |
| **Test Steps** | POST OTP request with mobile = `"abcd123456"` |
| **Expected Result** | HTTP 400; validation error |

---

## 13. Test Cases: Facility Registry Module

### TC-FAC-001: Create Facility (SADMIN)

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FAC-001 |
| **SRS Ref** | SRS-FAC-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as SADMIN <br> 2. POST `/api/v1/facilities/` with valid facility data including GPS coords within India bounds <br> 3. Assert 201 with facility_id <br> 4. Query DB: assert PostGIS point stored correctly (ST_AsText) |
| **Pass Criteria** | 201; row in DB; GPS stored as POINT geometry |

---

### TC-FAC-002: Bulk Import — Valid CSV

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FAC-002 |
| **SRS Ref** | SRS-FAC-05 |
| **Priority** | P1 |
| **Preconditions** | Valid CSV with 10 facility rows (all columns present, valid GPS, valid tiers) |
| **Test Steps** | 1. Login as FDA <br> 2. POST `/api/v1/facilities/import/` with multipart CSV <br> 3. Assert 200; import status `SUCCESS` <br> 4. Assert 10 facilities created in DB <br> 5. Assert ImportLog entry with rows_processed=10, rows_created=10 |
| **Pass Criteria** | All 10 facilities created; ImportLog status SUCCESS |

---

### TC-FAC-003: Bulk Import — Missing Required Column

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FAC-003 |
| **SRS Ref** | SRS-FAC-05 |
| **Priority** | P1 |
| **Preconditions** | CSV missing the `tier` column |
| **Test Steps** | 1. Login as FDA; upload CSV without `tier` column <br> 2. Assert 400; error message lists missing column <br> 3. Assert 0 facilities created in DB |
| **Pass Criteria** | HTTP 400; no DB rows created; ImportLog status FAILURE |

---

### TC-FAC-004: Bulk Import — Row-Level Validation Errors

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FAC-004 |
| **SRS Ref** | SRS-FAC-05 |
| **Priority** | P1 |
| **Preconditions** | CSV with 5 rows: 3 valid, 1 with invalid tier (`INVALID`), 1 with GPS outside India |
| **Test Steps** | 1. Upload CSV <br> 2. Assert response includes row-level errors for rows 4 and 5 <br> 3. Assert 0 rows committed (all-or-nothing) |
| **Pass Criteria** | Error report lists row 4 (tier) and row 5 (GPS); 0 rows committed; status PARTIAL_FAILURE |

---

### TC-FAC-005: Update Bed Availability

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FAC-005 |
| **SRS Ref** | SRS-BED-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as FDA at DH-NLG-001 <br> 2. POST `/api/v1/facilities/{id}/availability/` with `{"occupied_beds": 120}` <br> 3. Assert 200; `available_beds = total_beds - 120` <br> 4. Query DB: assert new row in facility_availability (not update) <br> 5. Assert `updated_at` is recent |
| **Pass Criteria** | New row appended; available_beds correct; no UPDATE to existing rows |

---

### TC-FAC-006: FDA Cannot Update Another Facility's Beds

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FAC-006 |
| **SRS Ref** | RBAC — facility scoping |
| **Priority** | P1 |
| **Preconditions** | FDA user assigned to DH-NLG-001 |
| **Test Steps** | 1. Login as FDA (DH-NLG-001) <br> 2. POST availability update for AH-KRM-001 (different facility) <br> 3. Assert 403 |
| **Pass Criteria** | HTTP 403; no DB row created for AH-KRM-001 |

---

### TC-FAC-007: Occupied Beds Cannot Exceed Total Beds

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FAC-007 |
| **SRS Ref** | SRS-BED-02 |
| **Priority** | P2 |
| **Test Steps** | POST bed update with `occupied_beds = 999` for a facility with `total_beds = 200` |
| **Expected Result** | HTTP 400; validation error "Occupied beds cannot exceed total beds" |

---

### TC-FAC-008: Mark Specialty Unavailable

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FAC-008 |
| **SRS Ref** | SRS-SPEC-02 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as SUPT at DH-NLG-001 <br> 2. POST to mark Cardiology as unavailable with reason "Cardiologist on leave" and restoration_date tomorrow <br> 3. Assert FacilitySpecialty `is_active = False` <br> 4. Run Finder for chest pain at Nalgonda mandal <br> 5. Assert DH-NLG-001 does NOT appear in results |
| **Pass Criteria** | Specialty marked inactive; facility excluded from Finder results |

---

## 14. Test Cases: Facility Finder Engine

### TC-FIND-001: Basic Finder — Happy Path

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-001 |
| **Title** | Finder returns ranked results for a valid condition |
| **SRS Ref** | SRS-FIND-01 through SRS-FIND-06 |
| **Priority** | P1 |
| **Preconditions** | PHC-NLG-001 is the referring facility; DH-NLG-001 and DH-KMR-001 both have Cardiology active and fresh bed data |
| **Test Steps** | 1. Login as MO at PHC-NLG-001 <br> 2. POST `/finder/search/` with mandal=Nalgonda, district=Nalgonda, condition=Chest Pain, urgency=Urgent <br> 3. Assert at least 1 result returned <br> 4. Assert DH-NLG-001 appears (closer to Nalgonda mandal) <br> 5. Assert results sorted: DH-NLG-001 before DH-KMR-001 (DH-NLG closer) <br> 6. Assert no SC or PHC facilities in results (tier must be > referring tier PHC) |
| **Pass Criteria** | DH-NLG-001 appears first; only DH/TH/AH/CHC tier results shown |

---

### TC-FIND-002: Finder — District Expansion When < 3 Results

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-002 |
| **SRS Ref** | SRS-FIND-09 |
| **Priority** | P1 |
| **Preconditions** | Only 1 Neurology-capable facility in Nalgonda district; Sangareddy district (neighbouring) has 2 Neurology facilities |
| **Test Steps** | 1. Search for Neurology from PHC-NLG-001, Nalgonda district <br> 2. Assert fewer than 3 results from Nalgonda <br> 3. Assert results include facilities from Sangareddy district <br> 4. Assert out-of-district results marked with `outside_district: true` flag |
| **Pass Criteria** | Expansion triggered; out-of-district facilities returned; marked accordingly |

---

### TC-FIND-003: Finder Excludes Zero-Bed Facilities for Non-Emergency

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-003 |
| **SRS Ref** | SRS-FIND-07 |
| **Priority** | P1 |
| **Preconditions** | DH-NLG-001 has `available_beds = 0` (fresh data); DH-KMR-001 has 70 available beds |
| **Test Steps** | 1. Search for Cardiology, urgency = Urgent <br> 2. Assert DH-NLG-001 does NOT appear in results <br> 3. Assert DH-KMR-001 appears |
| **Pass Criteria** | Zero-bed facility excluded; non-zero bed facility included |

---

### TC-FIND-004: Finder Includes Zero-Bed Facilities for Emergency

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-004 |
| **SRS Ref** | SRS-FIND-07 |
| **Priority** | P1 |
| **Preconditions** | DH-NLG-001 has `available_beds = 0` (fresh data) |
| **Test Steps** | 1. Search for Cardiology, urgency = Emergency <br> 2. Assert DH-NLG-001 IS included (Emergency overrides bed filter) <br> 3. Assert `is_at_capacity: true` flag set on that result |
| **Pass Criteria** | Zero-bed facility included for Emergency; `is_at_capacity` flag present |

---

### TC-FIND-005: Stale Bed Data Warning Levels

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-005 |
| **SRS Ref** | SRS-FIND-10, SRS-BED-04 |
| **Priority** | P1 |
| **Test Steps** | 1. Set test facilities with varying `updated_at` values: 1h ago (GREEN), 18h ago (YELLOW), 30h ago (ORANGE), 50h ago (RED) <br> 2. Run Finder; assert each result carries correct stale_level |
| **Pass Criteria** | All 4 stale levels correctly computed and returned |

---

### TC-FIND-006: Finder — No Specialty Mapping

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-006 |
| **SRS Ref** | SRS-FIND-02 |
| **Priority** | P2 |
| **Test Steps** | 1. Search with condition_label = "Unknown Rare Condition" (not in ConditionSpecialtyMap) <br> 2. Assert status code in response = `NO_SPECIALTY_MAPPING` <br> 3. Assert informative message displayed to user |
| **Pass Criteria** | `NO_SPECIALTY_MAPPING` status; user-friendly message shown |

---

### TC-FIND-007: Finder — ICD-10 Code Search

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-007 |
| **SRS Ref** | SRS-FIND-03 |
| **Priority** | P2 |
| **Test Steps** | 1. Search with `icd10_code = "I21"` (Acute MI) <br> 2. Assert Cardiology specialty resolved <br> 3. Assert Cardiology-capable facilities returned |
| **Pass Criteria** | ICD-10 code resolves to Cardiology; correct facilities returned |

---

### TC-FIND-008: Finder — Referring Facility Excluded from Results

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-008 |
| **SRS Ref** | SRS-FIND-05 |
| **Priority** | P1 |
| **Preconditions** | MO at DH-NLG-001 uses Finder (unusual but valid — DH can refer to TH) |
| **Test Steps** | 1. Login as SPEC at DH-NLG-001 <br> 2. Run Finder for Neurology <br> 3. Assert DH-NLG-001 itself does NOT appear in results |
| **Pass Criteria** | Referring facility excluded from its own Finder results |

---

### TC-FIND-009: Finder Returns Max 5 Results

| Field | Detail |
|-------|--------|
| **Test ID** | TC-FIND-009 |
| **SRS Ref** | SRS-FIND-08 |
| **Priority** | P2 |
| **Preconditions** | 10 General Medicine-capable DH/TH facilities within reach |
| **Test Steps** | Run Finder for General Medicine; assert result count ≤ 5 |
| **Pass Criteria** | Maximum 5 results returned |

---

## 15. Test Cases: Patient Module

### TC-PAT-001: Register New Patient

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PAT-001 |
| **SRS Ref** | SRS-PAT-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as MO <br> 2. POST `/api/v1/patients/` with valid patient data including mobile and Aadhaar <br> 3. Assert 201; patient_id returned <br> 4. Query DB: assert mobile stored as SHA-256 hash (not plaintext) <br> 5. Query DB: assert Aadhaar stored as binary (encrypted, not plaintext) <br> 6. Assert mobile_masked is `"90XXXXX001"` format |
| **Pass Criteria** | Patient created; mobile hashed; Aadhaar encrypted; mobile masked correctly |

---

### TC-PAT-002: Duplicate Mobile Number Rejected

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PAT-002 |
| **SRS Ref** | SRS-PAT-02 |
| **Priority** | P1 |
| **Test Steps** | 1. Register patient with mobile 8000000001 <br> 2. Attempt to register another patient with same mobile 8000000001 <br> 3. Assert 409 Conflict with error code `DUPLICATE` |
| **Pass Criteria** | HTTP 409; second patient not created |

---

### TC-PAT-003: Patient Search by Mobile

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PAT-003 |
| **SRS Ref** | SRS-PAT-03 |
| **Priority** | P1 |
| **Test Steps** | 1. GET `/api/v1/patients/search/?q=8000000001` <br> 2. Assert patient "Rajamma Devi" returned <br> 3. Assert Aadhaar NOT returned in search response (masked or absent) |
| **Pass Criteria** | Correct patient returned; Aadhaar not exposed in search results |

---

### TC-PAT-004: Patient Search by Name

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PAT-004 |
| **SRS Ref** | SRS-PAT-03 |
| **Priority** | P2 |
| **Test Steps** | 1. GET `/api/v1/patients/search/?q=Rajamma` <br> 2. Assert patient "Rajamma Devi" in results <br> 3. Assert partial name match works |
| **Pass Criteria** | Name search returns correct patient |

---

### TC-PAT-005: ASHA Cannot View Patients From Another Facility

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PAT-005 |
| **SRS Ref** | RBAC; facility scoping |
| **Priority** | P1 |
| **Preconditions** | Patient created by PHC-NLG-001 staff; ASHA user assigned to CHC-SNG-001 |
| **Test Steps** | Patient data should only be visible if referred from this ASHA's facility; assert search from CHC-SNG-001 ASHA cannot view PHC-NLG-001 patients (unless referred) |
| **Pass Criteria** | Facility scoping prevents cross-facility patient access |

---

## 16. Test Cases: Referral Module

### TC-REF-001: Create Referral — Happy Path

| Field | Detail |
|-------|--------|
| **Test ID** | TC-REF-001 |
| **SRS Ref** | SRS-REF-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as MO at PHC-NLG-001 <br> 2. POST `/api/v1/referrals/` with all required fields; receiving = DH-NLG-001; specialty = Cardiology <br> 3. Assert 201; referral_id format `TS-PHC-NLG-2026-XXXXXXXX` <br> 4. Assert referral_id is unique (create second referral; assert different sequence number) <br> 5. Assert initial status = `CREATED` <br> 6. Assert ReferralStatusLog has 1 entry with status=CREATED |
| **Pass Criteria** | Referral created; ID correctly formatted; status log entry created |

---

### TC-REF-002: Referral ID Sequence is Unique and Monotonically Increasing

| Field | Detail |
|-------|--------|
| **Test ID** | TC-REF-002 |
| **SRS Ref** | SRS-REF-02 |
| **Priority** | P1 |
| **Test Steps** | 1. Create 10 referrals from PHC-NLG-001 in 2026 <br> 2. Assert sequence numbers are 1 through 10 with no gaps or duplicates <br> 3. Simulate 50 concurrent referral creates (threading/async) <br> 4. Assert no duplicate referral IDs |
| **Pass Criteria** | No duplicate IDs under concurrent load; sequence numbers contiguous |

---

### TC-REF-003: Referral PDF Generated

| Field | Detail |
|-------|--------|
| **Test ID** | TC-REF-003 |
| **SRS Ref** | SRS-REF-06 |
| **Priority** | P1 |
| **Test Steps** | 1. Create a referral <br> 2. Wait up to 15s for PDF generation task <br> 3. GET `/api/v1/referrals/{id}/pdf/` <br> 4. Assert 200; Content-Type = `application/pdf` <br> 5. Download PDF; verify visually: contains referral_id, patient name, facility names, QR code, bilingual headers |
| **Pass Criteria** | PDF generated; contains required fields; QR code present; Telugu text renders |

---

### TC-REF-004: QR Code Encodes Referral ID

| Field | Detail |
|-------|--------|
| **Test ID** | TC-REF-004 |
| **SRS Ref** | SRS-REF-06 |
| **Priority** | P2 |
| **Test Steps** | 1. Generate referral PDF <br> 2. Decode QR code from PDF (using zxing or pyzbar) <br> 3. Assert decoded value = referral_id string |
| **Pass Criteria** | QR decodes to exact referral ID |

---

### TC-REF-005: Override Reason Required When Not Selecting Finder Result

| Field | Detail |
|-------|--------|
| **Test ID** | TC-REF-005 |
| **SRS Ref** | SRS-FIND-12 |
| **Priority** | P1 |
| **Test Steps** | 1. Run Finder; note top-3 recommended facilities <br> 2. Create referral to a facility NOT in the top-3 results without override_reason <br> 3. Assert 400; error indicates override_reason required <br> 4. Resubmit with override_reason = "Patient family preference" <br> 5. Assert 201; referral created |
| **Pass Criteria** | Referral to non-recommended facility rejected without override reason; accepted with it |

---

### TC-REF-006: Offline Referral Creation and Sync

| Field | Detail |
|-------|--------|
| **Test ID** | TC-REF-006 |
| **SRS Ref** | SRS-NFR-OFF03, SRS-NFR-OFF04 |
| **Priority** | P1 |
| **Test Steps** | 1. Load referral form page while online <br> 2. Disable network (DevTools or flight mode) <br> 3. Fill and submit referral form <br> 4. Assert form is NOT submitted to server; IndexedDB shows 1 pending entry with `TEMP-uuid` <br> 5. Assert offline banner visible <br> 6. Restore network <br> 7. Assert auto-sync fires; POST to `/api/v1/sync/referrals/` observed <br> 8. Assert real referral_id returned; IndexedDB entry removed <br> 9. Assert referral visible in MO's referral list |
| **Pass Criteria** | Offline storage; auto-sync on reconnect; real ID assigned; no data loss |

---

### TC-REF-007: Cancel Referral (Referring Side)

| Field | Detail |
|-------|--------|
| **Test ID** | TC-REF-007 |
| **SRS Ref** | SRS-REF-09 |
| **Priority** | P1 |
| **Test Steps** | 1. Create referral (status=CREATED) <br> 2. Login as MO (referring) <br> 3. POST `/api/v1/referrals/{id}/cancel/` with reason <br> 4. Assert status = CANCELLED <br> 5. Assert status log entry added <br> 6. Assert notification created for receiving facility staff |
| **Pass Criteria** | Status = CANCELLED; log entry; notification dispatched |

---

### TC-REF-008: SPEC Cannot Cancel a Referral Addressed to Their Facility

| Field | Detail |
|-------|--------|
| **Test ID** | TC-REF-008 |
| **SRS Ref** | RBAC; SRS-REF-09 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as SPEC at DH-NLG-001 (receiving facility) <br> 2. POST cancel on referral addressed to DH-NLG-001 <br> 3. Assert 403 |
| **Pass Criteria** | HTTP 403; cancellation blocked |

---

## 17. Test Cases: Referral State Machine

### TC-SM-001 through TC-SM-045: All State Transitions

The table below covers all valid and invalid transitions. Each row is a separate test case.

**Format:** TC-SM-NNN: {From Status} → {To Status} | Role | Expected HTTP

| TC-ID | From | To | Role | Expected |
|-------|------|----|------|----------|
| TC-SM-001 | CREATED | ACKNOWLEDGED | SPEC | 200 |
| TC-SM-002 | CREATED | ACKNOWLEDGED | COUNTER | 200 |
| TC-SM-003 | CREATED | ACKNOWLEDGED | SUPT | 200 |
| TC-SM-004 | CREATED | CANCELLED | MO (referring) | 200 |
| TC-SM-005 | CREATED | CANCELLED | ASHA (referring) | 200 |
| TC-SM-006 | CREATED | ACCEPTED | SPEC | 400 (skip ACKNOWLEDGED) |
| TC-SM-007 | CREATED | PATIENT_ARRIVED | COUNTER | 400 (invalid skip) |
| TC-SM-008 | ACKNOWLEDGED | ACCEPTED | SPEC | 200 |
| TC-SM-009 | ACKNOWLEDGED | DEFERRED | SPEC | 200 |
| TC-SM-010 | ACKNOWLEDGED | DEFERRED | SUPT | 200 |
| TC-SM-011 | ACKNOWLEDGED | REDIRECTED | SPEC | 200 |
| TC-SM-012 | ACKNOWLEDGED | CANCELLED | MO (referring) | 200 |
| TC-SM-013 | ACKNOWLEDGED | OUTCOME_RECORDED | SPEC | 400 (invalid skip) |
| TC-SM-014 | ACCEPTED | PATIENT_ARRIVED | COUNTER | 200 |
| TC-SM-015 | ACCEPTED | PATIENT_ARRIVED | SPEC | 200 |
| TC-SM-016 | ACCEPTED | PATIENT_ARRIVED | SUPT | 200 |
| TC-SM-017 | ACCEPTED | EXPIRED | System (Celery) | 200 |
| TC-SM-018 | ACCEPTED | CANCELLED | MO (referring) | 200 |
| TC-SM-019 | ACCEPTED | OUTCOME_RECORDED | SPEC | 400 (must go via PATIENT_ARRIVED) |
| TC-SM-020 | PATIENT_ARRIVED | OUTCOME_RECORDED | SPEC | 200 |
| TC-SM-021 | PATIENT_ARRIVED | CANCELLED | MO | 400 (terminal) |
| TC-SM-022 | PATIENT_ARRIVED | ACCEPTED | SPEC | 400 (backward transition) |
| TC-SM-023 | OUTCOME_RECORDED | CANCELLED | SADMIN | 400 (terminal) |
| TC-SM-024 | OUTCOME_RECORDED | ACCEPTED | SPEC | 400 (terminal) |
| TC-SM-025 | DEFERRED | ACCEPTED | SPEC | 400 (terminal) |
| TC-SM-026 | DEFERRED | ACKNOWLEDGED | SPEC | 400 (terminal) |
| TC-SM-027 | REDIRECTED | ACCEPTED | SUPT | 400 (terminal) |
| TC-SM-028 | CANCELLED | CREATED | MO | 400 (terminal) |
| TC-SM-029 | EXPIRED | ACCEPTED | SPEC | 400 (terminal) |
| TC-SM-030 | CREATED | ACKNOWLEDGED | ASHA | 403 (wrong role) |
| TC-SM-031 | CREATED | ACKNOWLEDGED | MO (referring side) | 403 (wrong facility) |
| TC-SM-032 | ACKNOWLEDGED | ACCEPTED | COUNTER | 403 (COUNTER cannot accept) |
| TC-SM-033 | ACKNOWLEDGED | DEFERRED | ASHA | 403 |
| TC-SM-034 | ACKNOWLEDGED | DEFERRED | COUNTER | 403 |
| TC-SM-035 | PATIENT_ARRIVED | OUTCOME_RECORDED | COUNTER | 403 (only SPEC) |
| TC-SM-036 | PATIENT_ARRIVED | OUTCOME_RECORDED | SUPT | 403 (only SPEC) |
| TC-SM-037 | CREATED | CANCELLED | SPEC (receiving side) | 403 (receiving cannot cancel) |
| TC-SM-038 | ACKNOWLEDGED | CANCELLED | SPEC (receiving side) | 403 |
| TC-SM-039 | ACCEPTED | CANCELLED | SUPT (receiving side) | 403 |
| TC-SM-040 | CREATED | EXPIRED | System auto-trigger | 200 (system-only; verify no user trigger) |
| TC-SM-041 | Referral at OTHER facility | ACCEPTED | SPEC (wrong facility) | 403 |
| TC-SM-042 | ACKNOWLEDGED | ACCEPTED | DHO | 403 (DHO is view-only) |
| TC-SM-043 | Any | Any | Unauthenticated | 401 |
| TC-SM-044 | CREATED | ACKNOWLEDGED | SPEC; status log checked | 200; log entry added with changed_by and timestamp |
| TC-SM-045 | ACCEPTED | EXPIRED | Celery (check escalation notification) | Notification created for referring MO |

---

## 18. Test Cases: SMS Module

### TC-SMS-001: Staff Triggers Patient SMS

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SMS-001 |
| **SRS Ref** | SRS-SMS-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Create referral; status = ACCEPTED <br> 2. Login as MO <br> 3. POST `/api/v1/referrals/{id}/sms/` <br> 4. Assert 200; `sms_dispatched: true` <br> 5. Assert SMSLog entry created with status=Sent <br> 6. Assert SMSLog.recipient_masked is in masked format (not plaintext mobile) <br> 7. Assert SMSLog.message_body contains referral_id, facility name, both Telugu and English content |
| **Pass Criteria** | SMS dispatched; log created; bilingual content; mobile masked in log |

---

### TC-SMS-002: SMS Content — Bilingual Verification

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SMS-002 |
| **SRS Ref** | SRS-SMS-03, SRS-L-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Trigger patient SMS <br> 2. Inspect SMSLog.message_body <br> 3. Assert message contains Telugu Unicode characters (code point range U+0C00–U+0C7F) <br> 4. Assert message contains English section after separator `---` <br> 5. Assert referral_id, facility name, specialty, address, contact number, urgency all present |
| **Pass Criteria** | Telugu section present; English section present; all required fields in SMS |

---

### TC-SMS-003: SMS Cannot Be Triggered for CREATED Status

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SMS-003 |
| **SRS Ref** | SRS-SMS-01 |
| **Priority** | P2 |
| **Preconditions** | Referral in CREATED status (not yet accepted) |
| **Test Steps** | POST SMS trigger for referral in CREATED status |
| **Expected Result** | HTTP 400; error "Cannot send patient SMS before referral is accepted" |

---

### TC-SMS-004: SMS Gateway Failure — Retry

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SMS-004 |
| **SRS Ref** | SRS-INT-SMS-04 |
| **Priority** | P1 |
| **Test Steps** | 1. Configure SMS gateway stub to return 500 on first 2 attempts <br> 2. Trigger SMS <br> 3. Assert Celery task retries (check Celery logs) <br> 4. Configure stub to succeed on 3rd attempt <br> 5. Assert SMSLog final status = Sent |
| **Pass Criteria** | Task retries; SMS eventually delivered; log updated |

---

## 19. Test Cases: Notifications Module

### TC-NOT-001: Notification Created on New Referral

| Field | Detail |
|-------|--------|
| **Test ID** | TC-NOT-001 |
| **SRS Ref** | SRS-NOT-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Create referral from PHC-NLG-001 to DH-NLG-001 <br> 2. Assert Notification records created for all SPEC, SUPT, COUNTER users at DH-NLG-001 <br> 3. Assert notification_type = `NEW_REFERRAL` <br> 4. Assert message contains referral_id and urgency <br> 5. Login as SPEC at DH-NLG-001; GET notification list; assert unread count > 0 |
| **Pass Criteria** | Notifications created for all receiving facility roles; unread count correct |

---

### TC-NOT-002: Emergency Referral Escalation

| Field | Detail |
|-------|--------|
| **Test ID** | TC-NOT-002 |
| **SRS Ref** | SRS-NOT-04 |
| **Priority** | P1 |
| **Test Steps** | 1. Create Emergency referral <br> 2. Set Celery task countdown to 2s (test config) <br> 3. Wait 3s <br> 4. Assert check_referral_escalation task ran <br> 5. Since referral is still in CREATED status (not acknowledged), assert DHO of Nalgonda district received escalation notification |
| **Pass Criteria** | Escalation notification created for DHO after timeout |

---

### TC-NOT-003: No Escalation if Referral Already Acknowledged

| Field | Detail |
|-------|--------|
| **Test ID** | TC-NOT-003 |
| **SRS Ref** | SRS-NOT-04 |
| **Priority** | P1 |
| **Test Steps** | 1. Create Emergency referral <br> 2. Immediately acknowledge (status → ACKNOWLEDGED) <br> 3. Wait for escalation task TTL <br> 4. Assert NO escalation notification for DHO |
| **Pass Criteria** | Escalation task fires but takes no action (referral already advanced) |

---

## 20. Test Cases: Ambulance Integration

### TC-AMB-001: Request 108 Ambulance

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AMB-001 |
| **SRS Ref** | SRS-INT-AMB-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as MO with referral in ACCEPTED status <br> 2. POST `/api/v1/referrals/{id}/ambulance/` <br> 3. Assert 200; AmbulanceRequest record created with status=REQUESTED <br> 4. Assert stub API received correct pickup/destination GPS coordinates <br> 5. Assert dispatch_id stored from stub response |
| **Pass Criteria** | AmbulanceRequest created; correct GPS sent to 108 API; dispatch_id stored |

---

### TC-AMB-002: 108 Webhook Callback Updates Status

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AMB-002 |
| **SRS Ref** | SRS-INT-AMB-03 |
| **Priority** | P1 |
| **Test Steps** | 1. Create AmbulanceRequest in REQUESTED status with dispatch_id `108-TEST-001` <br> 2. POST to `/api/v1/webhooks/ambulance/` with valid HMAC signature and body `{"dispatch_id": "108-TEST-001", "status": "DISPATCHED"}` <br> 3. Assert 200 acknowledged <br> 4. Assert AmbulanceRequest.status = DISPATCHED <br> 5. Assert notification created for referring MO |
| **Pass Criteria** | Status updated; notification dispatched |

---

### TC-AMB-003: Webhook Rejected Without Valid HMAC

| Field | Detail |
|-------|--------|
| **Test ID** | TC-AMB-003 |
| **SRS Ref** | SRS-INT-AMB-04 |
| **Priority** | P1 |
| **Test Steps** | 1. POST to ambulance webhook with invalid or missing `X-DHRS-Signature` header <br> 2. Assert 403 |
| **Pass Criteria** | HTTP 403; no DB changes |

---

## 21. Test Cases: Offline / PWA

### TC-PWA-001: Service Worker Registers on First Load

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PWA-001 |
| **SRS Ref** | SRS-NFR-OFF01 |
| **Priority** | P1 |
| **Test Steps** | 1. Open browser; navigate to DHRS URL <br> 2. Open DevTools → Application → Service Workers <br> 3. Assert service worker `sw.js` registered and status = activated <br> 4. Check DevTools → Cache Storage <br> 5. Assert referral form page, patient form page, and static assets are cached |
| **Pass Criteria** | Service worker active; key pages cached |

---

### TC-PWA-002: Referral Form Accessible Offline

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PWA-002 |
| **SRS Ref** | SRS-NFR-OFF02 |
| **Priority** | P1 |
| **Test Steps** | 1. Login; navigate to `/referrals/new/` while online <br> 2. Toggle DevTools to Offline mode <br> 3. Navigate away; navigate back to `/referrals/new/` <br> 4. Assert page loads from service worker cache <br> 5. Assert offline banner is visible |
| **Pass Criteria** | Form accessible offline; offline banner shown |

---

### TC-PWA-003: Offline Queue Survives Browser Restart

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PWA-003 |
| **SRS Ref** | SRS-NFR-OFF04 |
| **Priority** | P1 |
| **Test Steps** | 1. Create referral while offline; assert stored in IndexedDB <br> 2. Close browser completely <br> 3. Reopen browser; navigate to DHRS <br> 4. Assert IndexedDB still has pending referral <br> 5. Restore network <br> 6. Assert sync occurs and referral submitted |
| **Pass Criteria** | IndexedDB persists across browser restart; sync completes |

---

### TC-PWA-004: Multiple Offline Referrals Sync in Order

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PWA-004 |
| **SRS Ref** | SRS-NFR-OFF03 |
| **Priority** | P2 |
| **Test Steps** | 1. Create 3 referrals while offline <br> 2. Restore network <br> 3. Assert all 3 referrals submitted; all 3 get unique referral IDs <br> 4. Assert IndexedDB empty after sync |
| **Pass Criteria** | All 3 referrals synced; 3 unique IDs; no data loss |

---

## 22. Test Cases: RBAC and Security

### TC-SEC-001: RBAC — ASHA Cannot Access Analytics Dashboard

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-001 |
| **SRS Ref** | RBAC matrix |
| **Priority** | P1 |
| **Test Steps** | Login as ASHA; GET `/analytics/district/`; assert 403 |

---

### TC-SEC-002: RBAC — DHO Cannot Create Referral

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-002 |
| **Priority** | P1 |
| **Test Steps** | Login as DHO; POST `/api/v1/referrals/`; assert 403 |

---

### TC-SEC-003: RBAC — COUNTER Can Mark Arrived but Not Record Outcome

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-003 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as COUNTER <br> 2. POST mark-arrived → assert 200 <br> 3. POST outcome → assert 403 |

---

### TC-SEC-004: IDOR — Cannot Access Another Facility's Referral

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-004 |
| **SRS Ref** | SRS-NFR-SEC08 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as MO at PHC-NLG-001 <br> 2. Create referral from PHC-NLG-001 (referral_id_A) <br> 3. Get referral_id of a referral created by CHC-SNG-001 (referral_id_B) <br> 4. GET `/api/v1/referrals/referral_id_B/` <br> 5. Assert 403 or 404 |
| **Pass Criteria** | Cross-facility referral not accessible |

---

### TC-SEC-005: SQL Injection Attempt

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-005 |
| **SRS Ref** | OWASP A03 |
| **Priority** | P1 |
| **Test Steps** | 1. POST patient search with `q = "' OR '1'='1"` <br> 2. Assert no SQL error; normal empty result returned <br> 3. Assert Django ORM parameterisation prevents injection |
| **Pass Criteria** | No SQL error; no unintended data returned; query correctly parameterised |

---

### TC-SEC-006: XSS Attempt in Referral Fields

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-006 |
| **SRS Ref** | OWASP A07 |
| **Priority** | P1 |
| **Test Steps** | 1. Create referral with chief_complaint = `<script>alert('XSS')</script>` <br> 2. View referral detail page <br> 3. Assert no JavaScript alert fires <br> 4. Assert text rendered as escaped HTML: `&lt;script&gt;alert...` |
| **Pass Criteria** | XSS payload neutralised by Django auto-escaping |

---

### TC-SEC-007: CSRF Protection

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-007 |
| **SRS Ref** | SRS-NFR-SEC07 |
| **Priority** | P1 |
| **Test Steps** | 1. Login as MO <br> 2. POST `/api/v1/referrals/` WITHOUT CSRF token <br> 3. Assert 403 |
| **Pass Criteria** | HTTP 403 Forbidden — CSRF protection active |

---

### TC-SEC-008: Aadhaar Not Present in Logs

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-008 |
| **SRS Ref** | SRS-NFR-DP02 |
| **Priority** | P1 |
| **Test Steps** | 1. Register patient with Aadhaar `000000001234` <br> 2. Search application logs for `000000001234` <br> 3. Assert Aadhaar string does NOT appear in any log file |
| **Pass Criteria** | Aadhaar not logged |

---

### TC-SEC-009: Mobile Number Not in URL

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-009 |
| **SRS Ref** | SRS-NFR-SEC09 |
| **Priority** | P1 |
| **Test Steps** | Navigate through all DHRS pages and assert no URL contains a mobile number pattern (`9\d{9}` or `8\d{9}`) |
| **Pass Criteria** | Zero URLs contain mobile number in path or query string |

---

### TC-SEC-010: File Upload — Malicious File Rejected

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-010 |
| **SRS Ref** | SRS-NFR-SEC06 |
| **Priority** | P1 |
| **Test Steps** | 1. Attempt to upload a file with `.php` extension renamed to `.jpg` <br> 2. Assert file rejected (MIME type detection by magic bytes, not extension) <br> 3. Attempt to upload EICAR test virus file <br> 4. Assert ClamAV scan rejects the file with an appropriate error message |
| **Pass Criteria** | MIME spoofing rejected; EICAR virus rejected |

---

### TC-SEC-011: Security Headers Present

| Field | Detail |
|-------|--------|
| **Test ID** | TC-SEC-011 |
| **SRS Ref** | SRS-NFR-SEC02 |
| **Priority** | P1 |
| **Test Steps** | GET `/` and inspect response headers; assert all present: `Strict-Transport-Security`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Content-Security-Policy`, `Referrer-Policy` |
| **Pass Criteria** | All 5 security headers present with correct values |

---

## 23. Test Cases: Analytics and Dashboards

### TC-ANA-001: MO Dashboard Shows Correct Counts

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ANA-001 |
| **SRS Ref** | SRS-ANA-01 |
| **Priority** | P2 |
| **Test Steps** | 1. Create 3 referrals from PHC-NLG-001; 2 CREATED, 1 CANCELLED <br> 2. Login as MO at PHC-NLG-001 <br> 3. GET `/analytics/facility/` <br> 4. Assert `total = 3`, `by_status.CREATED = 2`, `by_status.CANCELLED = 1` |
| **Pass Criteria** | Dashboard counts match DB state |

---

### TC-ANA-002: DHO Dashboard Scoped to District

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ANA-002 |
| **SRS Ref** | SRS-ANA-02 |
| **Priority** | P2 |
| **Test Steps** | 1. Login as DHO for Nalgonda district <br> 2. GET `/analytics/district/` <br> 3. Assert only Nalgonda district referrals appear <br> 4. Assert no Karimnagar district referrals visible |
| **Pass Criteria** | District scoping enforced in analytics |

---

### TC-ANA-003: SADMIN Can View State-Wide Analytics

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ANA-003 |
| **Priority** | P2 |
| **Test Steps** | Login as SADMIN; access `/analytics/state/`; assert referrals from all districts shown |
| **Pass Criteria** | All district data visible to SADMIN |

---

## 24. Test Cases: Administration Module

### TC-ADM-001: Audit Log Created for Referral Creation

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ADM-001 |
| **SRS Ref** | SRS-ADM-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Create referral as MO <br> 2. Query AuditLog table <br> 3. Assert entry with action_type=`CREATE_REFERRAL`, user_id=MO's user_id, facility_id=MO's facility |
| **Pass Criteria** | Audit log entry created with correct fields |

---

### TC-ADM-002: Audit Log Created for Login

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ADM-002 |
| **SRS Ref** | SRS-ADM-01 |
| **Priority** | P1 |
| **Test Steps** | 1. Verify OTP (login) <br> 2. Assert AuditLog entry with action_type=`USER_LOGIN` <br> 3. Assert ip_address_masked is in `x.x.x.xxx` format |
| **Pass Criteria** | Login audit entry; IP masked |

---

### TC-ADM-003: SystemConfig Editable by SADMIN

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ADM-003 |
| **SRS Ref** | SRS-ADM-03 |
| **Priority** | P2 |
| **Test Steps** | 1. Login as SADMIN <br> 2. PUT `/api/v1/admin/config/BED_STALE_THRESHOLD_HOURS/` with `{"value": "24"}` <br> 3. Assert 200 <br> 4. Assert SystemConfig.get('BED_STALE_THRESHOLD_HOURS') returns '24' <br> 5. Run Finder; assert stale logic now uses 24h threshold |
| **Pass Criteria** | Config updated; takes effect immediately (Redis cache cleared) |

---

### TC-ADM-004: SystemConfig Not Editable by DHO

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ADM-004 |
| **Priority** | P1 |
| **Test Steps** | Login as DHO; PUT system config endpoint; assert 403 |

---

## 25. Non-Functional Test Cases

### TC-PERF-001: Facility Finder Response Time Under Load

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PERF-001 |
| **SRS Ref** | SRS-NFR-P01 |
| **Tool** | Locust |
| **Test Steps** | 1. Seed DB with 500 facilities across 33 districts with current bed data <br> 2. Ramp up to 200 concurrent users each running Finder searches <br> 3. Run for 5 minutes <br> 4. Collect p50, p90, p95, p99 response times |
| **Pass Criteria** | p95 ≤ 3000ms; p99 ≤ 5000ms; error rate < 0.1% |

---

### TC-PERF-002: Referral Creation Throughput

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PERF-002 |
| **SRS Ref** | SRS-NFR-P02 |
| **Tool** | Locust |
| **Test Steps** | 200 concurrent users creating referrals; 10-minute run |
| **Pass Criteria** | p95 ≤ 2000ms; 0 duplicate referral IDs; 0 data corruption |

---

### TC-PERF-003: System Under 500 Concurrent Users (Stress Test)

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PERF-003 |
| **SRS Ref** | SRS-NFR-S01 |
| **Tool** | Locust |
| **Test Steps** | Ramp to 500 concurrent users over 10 minutes; mixed workload (Finder 40%, referral create 20%, dashboard 30%, bed update 10%) |
| **Pass Criteria** | System degrades gracefully; no crashes; recovers when load drops below 200 |

---

### TC-PERF-004: Facility Finder DB Query Time

| Field | Detail |
|-------|--------|
| **Test ID** | TC-PERF-004 |
| **SRS Ref** | SRS-NFR-P01 |
| **Tool** | Django Debug Toolbar; PostgreSQL EXPLAIN ANALYZE |
| **Test Steps** | 1. Run a Finder query with EXPLAIN ANALYZE <br> 2. Assert spatial index (GIST) is used (not Seq Scan on gps_location) <br> 3. Assert total query planning + execution ≤ 500ms |
| **Pass Criteria** | GIST index used; query ≤ 500ms |

---

### TC-ACC-001: WCAG 2.1 AA Automated Scan

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ACC-001 |
| **SRS Ref** | SRS-NFR-UX06 |
| **Tool** | axe-core via Playwright |
| **Test Steps** | Run axe scan on: Login, Finder results, Referral form, Incoming referrals dashboard, Notification list |
| **Pass Criteria** | Zero WCAG Level A violations; zero Level AA violations |

---

### TC-ACC-002: Telugu Rendering on Android Chrome

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ACC-002 |
| **SRS Ref** | SRS-NFR-L02 |
| **Tool** | Physical Android device (Chrome) |
| **Test Steps** | 1. Toggle language to Telugu <br> 2. Navigate through: Login, Finder form, Finder results, Referral form, Incoming referrals <br> 3. Assert all labels, buttons, headings render in Telugu without truncation or overflow |
| **Pass Criteria** | All Telugu text visible and correct; no layout breakage |

---

### TC-ACC-003: Keyboard Navigation

| Field | Detail |
|-------|--------|
| **Test ID** | TC-ACC-003 |
| **SRS Ref** | SRS-NFR-UX07 |
| **Test Steps** | Using only keyboard (Tab, Enter, Space, Arrow keys): complete the full workflow: Login → Finder → Referral create → mark arrived |
| **Pass Criteria** | All actions completable without mouse; focus indicator always visible |

---

### TC-NFR-001: System Availability — Uptime Monitoring

| Field | Detail |
|-------|--------|
| **Test ID** | TC-NFR-001 |
| **SRS Ref** | SRS-NFR-A01 |
| **Test Steps** | Monitor `/health/` endpoint over a 30-day staging period <br> Assert uptime ≥ 99.5% |
| **Pass Criteria** | ≥ 99.5% uptime measured over monitoring period |

---

## 26. User Acceptance Testing (UAT) Scenarios

UAT is conducted with actual healthcare staff. Each scenario represents a realistic end-to-end workflow that a role would perform in the field.

### UAT-001: ASHA Worker — Refer a Patient (ASHA Role)

**Persona:** Anitha, ASHA worker at PHC Nalgonda
**Device:** Low-end Android phone (2020-era), Chrome browser, 4G signal
**Language:** Telugu

**Workflow:**
1. Open DHRS on Chrome; enter mobile number 9000000001
2. Receive SMS OTP; enter it
3. Confirm dashboard loads with Telugu interface
4. Tap "రోగిని నమోదు చేయండి" (Register Patient)
5. Enter patient Rajamma's details in Telugu
6. Tap "సౌకర్యం కనుగొనండి" (Find Facility) for chest pain
7. Review 3 results; note distance and bed count
8. Select District Hospital Nalgonda; confirm referral form auto-fills facility
9. Fill in chief complaint, examination findings, diagnosis
10. Submit referral; receive referral ID
11. Tap "SMS పంపండి" (Send SMS); confirm bilingual SMS sent to Rajamma

**Acceptance Criteria:**
- Entire workflow completable in under 5 minutes
- Telugu labels throughout; no English-only buttons
- SMS received by test mobile in Telugu + English
- Referral ID displayed clearly

---

### UAT-002: Medical Officer — Manage Today's Referrals

**Persona:** Dr. Ravi Kumar, MO at PHC Nalgonda
**Workflow:**
1. Login; view dashboard showing outgoing referrals
2. See notification: "Referral TS-PHC-NLG-2026-00000001 accepted by DH Nalgonda"
3. Click referral; view full detail
4. Download PDF; verify printable slip with QR code
5. Note bed availability at receiving facility
6. Cancel a Routine referral (patient recovered before transport)

**Acceptance Criteria:**
- Dashboard shows correct referral statuses
- PDF downloads and prints correctly
- Cancellation reason recorded; receiving facility notified

---

### UAT-003: Specialist at District Hospital — Handle Incoming Referrals

**Persona:** Dr. Sunitha Rao, Cardiologist at District Hospital Nalgonda
**Workflow:**
1. Login; see incoming referrals list sorted by urgency (Emergency first)
2. Acknowledge Emergency referral for chest pain
3. Accept referral; note "Patient may now proceed" confirmation
4. Patient arrives; Counter staff marks arrived (UAT-004 does this)
5. Record outcome: Admitted; Confirmed diagnosis: Acute MI; Treatment: Thrombolysis

**Acceptance Criteria:**
- Urgency-sorted incoming list (Emergency at top)
- Acknowledge and Accept buttons accessible
- Outcome form captures diagnosis and treatment
- Outcome triggers notification to referring MO

---

### UAT-004: Counter/Reception — Mark Patient Arrived

**Persona:** Mahesh, Reception at District Hospital Nalgonda
**Workflow:**
1. Patient arrives with paper referral slip showing QR code
2. Scan QR code or manually enter Referral ID in search
3. Assert referral details pulled up instantly
4. Click "Patient Arrived"
5. Confirm notification sent to specialist

**Acceptance Criteria:**
- Referral lookup by ID is fast (< 2 seconds)
- QR-based lookup works on mobile camera scan
- Mark arrived button visible to COUNTER role

---

### UAT-005: FDA — Update Bed Data Twice Daily

**Persona:** Laxmi Prasad, Facility Data Administrator
**Workflow:**
1. Login at 8:00 AM
2. Navigate to Bed Update screen for District Hospital Nalgonda
3. Enter current occupied beds: 145 (out of 200 total)
4. Assert available beds = 55 shown immediately
5. Update specialty: Neurology currently unavailable; doctor on leave
6. Set restoration date
7. Assert facility is excluded from Finder results for Neurology
8. At 2:00 PM, update occupied beds again: 160

**Acceptance Criteria:**
- Bed update is simple (1 field, 1 submit)
- Specialty unavailability takes effect immediately
- Stale data warning appears if not updated in 12+ hours (tested next morning)

---

### UAT-006: DHO — District Overview

**Persona:** Dr. Padma Lakshmi, District Health Officer, Nalgonda
**Workflow:**
1. Login; see district dashboard for Nalgonda
2. View total referrals this month by facility
3. Identify 2 facilities with stale bed data (red indicator)
4. View facilities with highest referral rejection/deferral rate
5. Export monthly summary as PDF

**Acceptance Criteria:**
- Dashboard loads in < 5 seconds
- Stale facilities clearly highlighted
- Export function generates readable PDF

---

### UAT-007: Offline Referral in Low Connectivity Zone

**Persona:** ASHA worker in a village with no network signal
**Device:** Android phone, flight mode simulation
**Workflow:**
1. Enable flight mode on phone (simulate no signal)
2. Navigate to referral form (loads from cache)
3. Assert orange "You are offline" banner visible
4. Fill complete referral form; submit
5. Assert message: "Referral saved offline. Will be submitted when connected."
6. Disable flight mode (restore signal)
7. Assert sync banner: "Submitting 1 offline referral..."
8. Assert real referral ID appears; "Sync complete" message

**Acceptance Criteria:**
- Form fully functional offline
- No data loss during sync
- User clearly informed of offline status throughout

---

### UAT-008: Language Toggle (Telugu ↔ English)

**Persona:** Any staff member
**Workflow:**
1. Login; default language = English
2. Toggle to Telugu
3. Assert all navigation labels, form labels, button text in Telugu
4. Toggle back to English
5. Assert immediate switch; session remembers preference
6. Logout; login again; assert preference persists

**Acceptance Criteria:**
- Toggle is prominent; one click
- All text (not just headings) translates
- Preference persists across logout/login

---

## 27. Traceability Matrix

### Requirements → Test Cases

| SRS Requirement | Test Cases |
|----------------|-----------|
| SRS-AUTH-01 (OTP request) | TC-AUTH-001, TC-AUTH-002, TC-AUTH-007 |
| SRS-AUTH-02 (OTP verify) | TC-AUTH-001 |
| SRS-AUTH-03 (Session creation) | TC-AUTH-001, TC-AUTH-006 |
| SRS-AUTH-04 (OTP expiry/attempts) | TC-AUTH-004, TC-AUTH-005 |
| SRS-AUTH-05 (Rate limiting) | TC-AUTH-003 |
| SRS-AUTH-06 (Logout) | TC-AUTH-008 |
| SRS-FIND-01 (Finder — condition to specialty) | TC-FIND-001, TC-FIND-007 |
| SRS-FIND-02 (Finder — no mapping) | TC-FIND-006 |
| SRS-FIND-03 (Finder — ICD-10) | TC-FIND-007 |
| SRS-FIND-05 (Finder — tier filter) | TC-FIND-001 |
| SRS-FIND-07 (Finder — bed filter) | TC-FIND-003, TC-FIND-004 |
| SRS-FIND-08 (Finder — max results) | TC-FIND-009 |
| SRS-FIND-09 (Finder — district expansion) | TC-FIND-002 |
| SRS-FIND-10 (Stale data warning) | TC-FIND-005 |
| SRS-FIND-12 (Override reason) | TC-REF-005 |
| SRS-PAT-01 (Patient registration) | TC-PAT-001 |
| SRS-PAT-02 (Duplicate mobile) | TC-PAT-002 |
| SRS-PAT-03 (Patient search) | TC-PAT-003, TC-PAT-004 |
| SRS-REF-01 (Referral creation) | TC-REF-001 |
| SRS-REF-02 (Referral ID format) | TC-REF-001, TC-REF-002 |
| SRS-REF-06 (PDF generation) | TC-REF-003, TC-REF-004 |
| SRS-REF-09 (Cancellation) | TC-REF-007, TC-REF-008 |
| SRS-BED-01 (Bed update) | TC-FAC-005 |
| SRS-BED-02 (Bed validation) | TC-FAC-007 |
| SRS-BED-04 (Stale threshold) | TC-FIND-005 |
| SRS-SPEC-02 (Specialty unavailable) | TC-FAC-008 |
| SRS-SMS-01 (Patient SMS trigger) | TC-SMS-001, TC-SMS-003 |
| SRS-SMS-03 (Bilingual SMS) | TC-SMS-002 |
| SRS-NOT-01 (Notification on referral) | TC-NOT-001 |
| SRS-NOT-04 (Escalation) | TC-NOT-002, TC-NOT-003 |
| SRS-INT-AMB-01 (108 dispatch) | TC-AMB-001 |
| SRS-INT-AMB-03 (108 webhook) | TC-AMB-002 |
| SRS-INT-AMB-04 (108 webhook security) | TC-AMB-003 |
| SRS-FAC-05 (Bulk import) | TC-FAC-002, TC-FAC-003, TC-FAC-004 |
| SRS-ADM-01 (Audit log) | TC-ADM-001, TC-ADM-002 |
| SRS-ADM-03 (System config) | TC-ADM-003, TC-ADM-004 |
| SRS-NFR-P01 (Performance — Finder) | TC-PERF-001, TC-PERF-004 |
| SRS-NFR-P02 (Performance — referral create) | TC-PERF-002 |
| SRS-NFR-S01 (Scalability — 500 users) | TC-PERF-003 |
| SRS-NFR-A01 (Availability 99.5%) | TC-NFR-001 |
| SRS-NFR-OFF01 (Service worker) | TC-PWA-001 |
| SRS-NFR-OFF02 (Offline form) | TC-PWA-002 |
| SRS-NFR-OFF03 (Offline queue) | TC-PWA-004 |
| SRS-NFR-OFF04 (Queue persistence) | TC-PWA-003 |
| SRS-NFR-SEC02 (Security headers) | TC-SEC-011 |
| SRS-NFR-SEC06 (File upload security) | TC-SEC-010 |
| SRS-NFR-SEC07 (CSRF) | TC-SEC-007 |
| SRS-NFR-SEC08 (IDOR) | TC-SEC-004 |
| SRS-NFR-SEC09 (No PII in URLs) | TC-SEC-009 |
| SRS-NFR-DP02 (Aadhaar not logged) | TC-SEC-008 |
| SRS-NFR-UX06 (WCAG 2.1 AA) | TC-ACC-001 |
| SRS-NFR-UX07 (Keyboard nav) | TC-ACC-003 |
| SRS-NFR-L02 (Telugu rendering) | TC-ACC-002 |
| All state transitions | TC-SM-001 to TC-SM-045 |
| All 8 role permissions | TC-SEC-001 to TC-SEC-003; TC-SM-030 to TC-SM-039; TC-FAC-006; TC-PAT-005 |

---

## Appendix A: Test Automation Framework Structure

```
dhrs-tests/
├── unit/                          ← pytest unit tests
│   ├── test_auth_services.py      ← OTP rate limit, hash, verify
│   ├── test_finder_engine.py      ← Algorithm unit tests (mocked DB)
│   ├── test_referral_service.py   ← State machine; ID generation
│   ├── test_patient_service.py    ← Encryption; duplicate detection
│   ├── test_sms_service.py        ← Template building; gateway client
│   └── test_encryption.py        ← AES-GCM encrypt/decrypt round-trip
│
├── integration/                   ← pytest-django integration tests
│   ├── test_auth_flow.py          ← Full OTP → session flow with Redis
│   ├── test_finder_postgis.py     ← Real PostGIS distance queries
│   ├── test_referral_lifecycle.py ← Full referral lifecycle DB tests
│   ├── test_bulk_import.py        ← CSV/Excel import with real DB
│   ├── test_celery_tasks.py       ← Task execution in eager mode
│   └── test_webhook_ambulance.py  ← HMAC verify + DB update
│
├── api/                           ← DRF APIClient tests
│   ├── test_auth_api.py
│   ├── test_finder_api.py
│   ├── test_referral_api.py
│   ├── test_facility_api.py
│   ├── test_patient_api.py
│   └── test_sync_api.py
│
├── e2e/                           ← Playwright browser tests
│   ├── test_login.py
│   ├── test_finder_flow.py
│   ├── test_referral_create.py
│   ├── test_offline_sync.py
│   └── test_accessibility.py
│
├── performance/                   ← Locust load test scripts
│   ├── locustfile.py
│   ├── scenarios/finder.py
│   └── scenarios/referral_create.py
│
├── fixtures/                      ← Test data
│   ├── facilities_test.json
│   ├── users_test.json
│   ├── patients_test.json
│   ├── mandal_centroids_nalgonda.json
│   └── specialties.json
│
├── conftest.py                    ← pytest fixtures (test DB, client, users)
├── pytest.ini
└── requirements-test.txt
```

## Appendix B: Locust Load Test Script (Facility Finder)

```python
# performance/scenarios/finder.py

from locust import HttpUser, task, between
import json

class FinderUser(HttpUser):
    wait_time = between(1, 3)
    token = None

    def on_start(self):
        # Login via OTP (using DEV bypass OTP)
        self.client.post('/api/v1/auth/otp/request/', json={"mobile": "9000000002"})
        resp = self.client.post('/api/v1/auth/otp/verify/',
                                json={"mobile": "9000000002", "otp": "999999"})
        assert resp.status_code == 200

    @task(4)
    def facility_finder_search(self):
        self.client.post('/finder/search/', data={
            'mandal':          'Nalgonda',
            'district':        'Nalgonda',
            'condition_label': 'Chest Pain',
            'icd10_code':      'I21',
            'urgency':         'Urgent',
        }, name='/finder/search/')

    @task(2)
    def view_referral_list(self):
        self.client.get('/referrals/', name='/referrals/')

    @task(1)
    def view_dashboard(self):
        self.client.get('/dashboard/', name='/dashboard/')
```

---

*End of Test Strategy and Test Plan v1.0*

*This document is the primary QA reference for DHRS Phase 1. All test cases must be reviewed by the Development Lead and DoH Technical Representative before execution. Any deviation from this plan must be documented with justification and approved.*
