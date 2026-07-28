# User Acceptance Testing (UAT) Document
## Digital Hospital Referral System (DHRS)
### Department of Health, Medical and Family Welfare, Telangana

---

**Document Version:** 1.0
**Date:** June 30, 2026
**Status:** Draft for Review
**Prepared For:** Department of Health, Medical and Family Welfare, Telangana
**Based On:** BRD v1.2 — Digital Hospital Referral System

---

## Revision History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-06-30 | Initial draft |

---

## Table of Contents

1. [Introduction and Purpose](#1-introduction-and-purpose)
2. [UAT Scope](#2-uat-scope)
3. [UAT Participants and Roles](#3-uat-participants-and-roles)
4. [Test Environment and Prerequisites](#4-test-environment-and-prerequisites)
5. [UAT Entry and Exit Criteria](#5-uat-entry-and-exit-criteria)
6. [Test Data Requirements](#6-test-data-requirements)
7. [Test Execution Process](#7-test-execution-process)
8. [Test Scenarios and Test Cases](#8-test-scenarios-and-test-cases)
   - [Module 1: Authentication and User Management](#module-1-authentication-and-user-management)
   - [Module 2: Facility Finder](#module-2-facility-finder)
   - [Module 3: Patient Registration](#module-3-patient-registration)
   - [Module 4: Referral Creation](#module-4-referral-creation)
   - [Module 5: Staff-Triggered Patient SMS](#module-5-staff-triggered-patient-sms)
   - [Module 6: Receiving Facility Workflow](#module-6-receiving-facility-workflow)
   - [Module 7: Facility Registry and Data Management](#module-7-facility-registry-and-data-management)
   - [Module 8: Ambulance and Transport Coordination](#module-8-ambulance-and-transport-coordination)
   - [Module 9: eSanjeevani Teleconsultation Integration](#module-9-esanjeevani-teleconsultation-integration)
   - [Module 10: Analytics and Reporting](#module-10-analytics-and-reporting)
   - [Module 11: Non-Functional and Cross-Cutting Tests](#module-11-non-functional-and-cross-cutting-tests)
9. [End-to-End Workflow Tests](#9-end-to-end-workflow-tests)
10. [Defect Management](#10-defect-management)
11. [UAT Sign-Off](#11-uat-sign-off)
12. [Appendix: Test Case Quick Reference](#12-appendix-test-case-quick-reference)

---

## 1. Introduction and Purpose

This document defines the User Acceptance Testing (UAT) plan and test cases for the **Digital Hospital Referral System (DHRS)** — a web-based platform enabling government healthcare staff in Telangana to identify appropriate referral facilities, create digital referrals, and communicate referral details to patients via SMS.

**Purpose of UAT:**
- Verify that the system meets the business requirements defined in BRD v1.2
- Validate that real end users (healthcare workers, administrators, specialists) can perform their workflows correctly
- Confirm the system is fit for pilot deployment in target districts
- Identify defects before go-live that would block clinical or administrative workflows

**UAT is not:**
- Performance load testing (handled separately)
- Penetration / security testing (handled separately)
- Unit or integration testing (completed by the development team prior to UAT)

---

## 2. UAT Scope

### In Scope

| Area | Description |
|------|-------------|
| Authentication | Mobile + OTP login, session management, role-based access |
| Facility Finder | Condition-based search, facility ranking, facility detail display |
| Patient Registration | New patient entry, returning patient lookup, Aadhaar masking |
| Referral Creation | Referral form, urgency levels, attachment, Referral ID generation, PDF |
| Patient SMS | Staff-triggered bilingual SMS, alternate number, retry on failure |
| Receiving Facility | Dashboard, accept/defer/redirect, patient arrival, outcome recording |
| Facility Data Management | Manual bed update, specialty status, bulk import/export |
| Ambulance Integration | 108 dispatch request, status tracking, fallback display |
| eSanjeevani Integration | Teleconsult launch, convert-to-referral flow |
| Analytics | Doctor / DHO / State dashboards, export to PDF and Excel |
| Offline Resilience | Form composition offline, queued submission on reconnect |
| Language | Telugu / English UI toggle, bilingual SMS content |
| Accessibility | Touch targets, high-contrast mode, mobile responsiveness |

### Out of Scope for UAT

- Private hospital integration
- Patient-facing portal
- ABHA / ABDM patient identity API (Phase 2)
- Aadhaar eKYC authentication (Phase 2)
- Employee ID + OTP authentication (Phase 2)
- Inter-state referrals

---

## 3. UAT Participants and Roles

| Role | Responsibility |
|------|---------------|
| **UAT Lead (Program Management)** | Overall coordination; defect triage; sign-off recommendation |
| **Medical Officer (PHC/CHC)** | Execute referral creation and facility finder test cases |
| **ANM / ASHA Worker** | Execute facility finder and basic referral test cases on mobile |
| **Receiving Specialist / Doctor** | Execute incoming referral, patient arrival, and outcome test cases |
| **Counter / Front Desk Staff** | Execute referral-by-ID lookup and patient registration test cases |
| **Facility Data Administrator** | Execute bed update, specialty status, and bulk import test cases |
| **Medical Superintendent** | Execute accept/defer/redirect and facility dashboard test cases |
| **District Health Officer** | Execute DHO analytics and escalation alert test cases |
| **System Administrator** | Execute user management and state-level configuration test cases |
| **IT / NIC Representative** | Observe infrastructure, connectivity, and security-related tests |
| **QA Observer** | Record test results; log defects; does not execute tests |

---

## 4. Test Environment and Prerequisites

### Environment

| Item | Detail |
|------|--------|
| **UAT Environment URL** | [To be confirmed by IT/NIC] |
| **Hosting** | NIC MeghRaj (UAT instance, isolated from production) |
| **Browser Requirements** | Chrome 90+, Firefox 88+, Samsung Internet 14+, Safari 14+ |
| **Devices** | Desktop (Windows/Linux), Android smartphone (minimum 360 px width) |
| **Network** | Tests to be run on both broadband and simulated 3G to validate low-connectivity behavior |

### Prerequisites Before UAT Begins

- [ ] All functional development is complete; QA sign-off received
- [ ] UAT environment deployed and accessible
- [ ] Test user accounts created for all roles (see Section 6)
- [ ] Test facility data loaded (pilot district facilities — Nalgonda, Vikarabad)
- [ ] Test condition-to-specialty mapping table configured
- [ ] SMS gateway connected to test SMS sender ID (non-production DLT registered ID)
- [ ] 108 API sandbox connected or mock endpoint configured
- [ ] eSanjeevani sandbox / mock available
- [ ] Test patient mobile numbers available (use internal test SIMs to verify actual SMS delivery)
- [ ] All testers have received a 1-hour orientation session on system navigation
- [ ] Defect tracking tool (e.g., Jira or Excel tracker) set up and shared

---

## 5. UAT Entry and Exit Criteria

### Entry Criteria (UAT may begin only when all are met)

- [ ] QA team has signed off on system testing completion
- [ ] Zero open Critical or Blocker defects from QA testing
- [ ] UAT environment is stable with less than 2% error rate on smoke tests
- [ ] All test data is seeded in the UAT environment
- [ ] All UAT participants have completed orientation
- [ ] Test devices and network access are ready

### Exit Criteria (UAT is complete and sign-off can proceed when all are met)

- [ ] 100% of test cases executed
- [ ] 100% of Critical test cases passed (no open Critical or Blocker defects)
- [ ] ≥ 95% of High priority test cases passed
- [ ] All remaining open defects are triaged; non-blocker defects have agreed resolution dates
- [ ] All end-to-end workflow tests passed
- [ ] UAT participants have signed off on their respective modules

---

## 6. Test Data Requirements

### Test User Accounts

| User ID | Role | Assigned Facility | Mobile (Test) |
|---------|------|-------------------|---------------|
| TST-MO-001 | Medical Officer | PHC Miryalaguda, Nalgonda | Test SIM 1 |
| TST-ANM-001 | ANM / ASHA | Sub-Center Devarakonda | Test SIM 2 |
| TST-SPEC-001 | Receiving Specialist (OBG) | CHC Tandur, Vikarabad | Test SIM 3 |
| TST-SPEC-002 | Receiving Specialist (Ortho) | District Hospital Nalgonda | Test SIM 4 |
| TST-FRONT-001 | Counter / Front Desk | CHC Tandur | Test SIM 5 |
| TST-FDA-001 | Facility Data Administrator | District Hospital Nalgonda | Test SIM 6 |
| TST-SUPT-001 | Medical Superintendent | District Hospital Nalgonda | Test SIM 7 |
| TST-DHO-001 | District Health Officer | Nalgonda District | Test SIM 8 |
| TST-SA-001 | State Admin / System Admin | State Health Dept | Test SIM 9 |

### Test Facilities (Seed Data)

| Facility Code | Name | Tier | District | Beds | Specialties Active |
|---------------|------|------|----------|------|-------------------|
| TST-SC-NLG-01 | SC Devarakonda | Level 1 | Nalgonda | 0 | Basic only |
| TST-PHC-NLG-01 | PHC Miryalaguda | Level 2 | Nalgonda | 6 | General Medicine |
| TST-CHC-VKB-01 | CHC Tandur | Level 3 | Vikarabad | 30 | OBG, General Medicine, Paediatrics |
| TST-AH-NLG-01 | Area Hospital Suryapet | Level 4 | Nalgonda | 120 | OBG, Surgery, Orthopaedics, Medicine |
| TST-DH-NLG-01 | District Hospital Nalgonda | Level 5 | Nalgonda | 300 | All General Specialties |
| TST-TH-HYD-01 | Gandhi Hospital Hyderabad | Level 6 | Hyderabad | 1200 | All Super Specialties |

### Test Patients

| Patient Ref | Name | Age | Sex | Village | Mandal | Mobile |
|-------------|------|-----|-----|---------|--------|--------|
| PAT-001 | Ramaiah K | 45 | M | Peddavura | Miryalaguda | Test SIM A |
| PAT-002 | Lakshmi D | 28 | F | Thimmapur | Devarakonda | Test SIM B |
| PAT-003 | Srinivas R | 62 | M | Chandampet | Chandampet | Test SIM C |
| PAT-004 (returning) | Anitha M | 34 | F | Kodad | Kodad | Test SIM D |

### Test SMS Numbers

Use designated internal test SIMs only. Do not use real patient mobile numbers.

### Bulk Import Test File

Prepare an Excel file with 20 test facility rows:
- 15 valid rows (all mandatory fields complete)
- 3 rows with missing mandatory fields (Name, District, Tier)
- 1 row with an unrecognized tier value
- 1 row with invalid GPS coordinates format

---

## 7. Test Execution Process

1. **Each test case is executed by the designated tester** from the UAT participants list.
2. **The QA observer records the result** for each step: Pass / Fail / Blocked.
3. **For each Fail**, the observer raises a defect ticket immediately with: Test Case ID, step that failed, expected result, actual result, screenshot, and severity.
4. **Severity Classification:**
   - **Critical/Blocker:** System is unusable for this workflow; blocks core clinical function
   - **High:** Major function is broken; workaround is not acceptable
   - **Medium:** Function is impaired; workaround exists
   - **Low:** Minor cosmetic or wording issue; no functional impact
5. **Retests:** After a defect is fixed, the specific test case is re-executed and re-recorded.
6. **Daily status meeting** at end of each test day to review progress and defect backlog.

---

## 8. Test Scenarios and Test Cases

### Module 1: Authentication and User Management

**Tester Role:** System Administrator, Medical Officer, ANM

---

**TC-AUTH-01: Successful login with valid mobile number and OTP**

| Field | Detail |
|-------|--------|
| Requirement | FR-AUTH-01, FR-AUTH-02 |
| Priority | Critical |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Open DHRS URL in Chrome on desktop | Login page loads within 3 seconds; displays Mobile Number field and "Send OTP" button; available in Telugu and English |
| 2 | Enter registered mobile number (Test SIM 1); click "Send OTP" | OTP is sent to the registered mobile; screen shows OTP entry field; message "OTP sent to XXXX XX XXXX" displayed |
| 3 | Enter correct OTP within 5 minutes; click "Verify" | Login succeeds; user is redirected to the Medical Officer home dashboard; user's name and assigned facility (PHC Miryalaguda) are displayed |
| 4 | Verify that role-appropriate navigation is visible | Navigation shows: Find a Facility, Create Referral, My Referrals — but does NOT show admin options (User Management, Import Facility Data) |

---

**TC-AUTH-02: OTP expiry enforcement**

| Field | Detail |
|-------|--------|
| Requirement | FR-AUTH-02 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Request OTP; wait 6 minutes (past the 5-minute validity window) | — |
| 2 | Enter the expired OTP; click "Verify" | System rejects the OTP with message: "OTP has expired. Please request a new one." Login does not proceed. |
| 3 | Click "Resend OTP"; enter new OTP within 5 minutes | Login succeeds |

---

**TC-AUTH-03: OTP rate limit enforcement**

| Field | Detail |
|-------|--------|
| Requirement | FR-AUTH-02 |
| Priority | High |
| Tester | QA Observer |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Click "Send OTP" three times in succession for the same mobile number | First 3 OTPs are sent (or only the 3rd is valid); after the 3rd request, counter is at limit |
| 2 | Attempt a 4th "Send OTP" within the same hour | System blocks the request; displays: "Too many OTP requests. Please try again after [time]." No OTP is sent. |

---

**TC-AUTH-04: Unregistered mobile number blocked**

| Field | Detail |
|-------|--------|
| Requirement | FR-AUTH-03 |
| Priority | High |
| Tester | QA Observer |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Enter a mobile number that has not been registered by an admin; click "Send OTP" | System displays: "This mobile number is not registered. Please contact your System Administrator." No OTP is sent. |

---

**TC-AUTH-05: Session timeout after inactivity**

| Field | Detail |
|-------|--------|
| Requirement | FR-AUTH-05 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in successfully | Home dashboard loads |
| 2 | Leave the browser idle for 30 minutes without any interaction | — |
| 3 | Attempt to navigate to any page or perform any action | System redirects to login page; displays "Your session has expired. Please log in again." No data from the previous session is accessible. |

---

**TC-AUTH-06: Role-based access — ANM cannot access admin functions**

| Field | Detail |
|-------|--------|
| Requirement | FR-AUTH-04, BR-08 |
| Priority | High |
| Tester | ANM (TST-ANM-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as ANM (TST-ANM-001) | Home dashboard shows ANM-appropriate options only |
| 2 | Attempt to access User Management or Import Facility Data via URL manipulation | System denies access; returns 403 Forbidden or redirects to home with "Access Denied" message |

---

**TC-AUTH-07: System Administrator creates a new user**

| Field | Detail |
|-------|--------|
| Requirement | FR-AUTH-03 |
| Priority | High |
| Tester | System Admin (TST-SA-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as System Admin | Admin dashboard is accessible |
| 2 | Navigate to User Management → Add New User | User creation form is displayed with fields: Name, Mobile Number, Role, Assigned Facility |
| 3 | Fill in all fields; select Role = Medical Officer; Facility = PHC Miryalaguda; submit | User is created; confirmation message shown; new mobile number can now receive OTP to log in |
| 4 | Attempt to save with Mobile Number field empty | System displays a validation error; user is not created |

---

### Module 2: Facility Finder

**Tester Role:** Medical Officer, ANM

---

**TC-FIND-01: Search by condition returns ranked facility list**

| Field | Detail |
|-------|--------|
| Requirement | FR-FIND-01, FR-FIND-02, FR-FIND-03, FR-FIND-04 |
| Priority | Critical |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as Medical Officer at PHC Miryalaguda; click "Find a Facility" | Facility Finder page loads |
| 2 | In the condition/symptom search box, type "High-risk pregnancy"; select from suggestions | System maps the condition to specialty: OBG |
| 3 | Click "Search" | Results load within 3 seconds; a ranked list of facilities appears showing: CHC Tandur (Level 3), Area Hospital Suryapet (Level 4), District Hospital Nalgonda (Level 5) |
| 4 | Verify each facility card in the results | Each card displays: Facility name, Tier level (Level 3/4/5), Distance from patient's mandal, Available specialties (OBG shown as active), Last-reported bed availability, Address, Contact number |
| 5 | Verify ranking order | Facilities are ordered by distance (nearest first); for equal distances, higher bed availability ranks first |
| 6 | Verify Sub-Center (TST-SC-NLG-01) does NOT appear in results | Sub-centers are filtered out as they are at a lower tier than the referring PHC and do not have OBG capability |

---

**TC-FIND-02: Search by free-text symptom**

| Field | Detail |
|-------|--------|
| Requirement | FR-FIND-01 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | In Facility Finder, type "fracture" in the search box | System suggests "Trauma / fractures / road accident injuries" from the condition list |
| 2 | Select the suggestion; click "Search" | Results show facilities with Orthopaedics / Surgery capability |

---

**TC-FIND-03: Facility with stale bed data shows warning**

| Field | Detail |
|-------|--------|
| Requirement | FR-FAC-05, FR-FIND-04 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) — pre-condition: seed TST-DH-NLG-01 with bed data last updated 13 hours ago |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Search for a condition served by District Hospital Nalgonda | District Hospital appears in results |
| 2 | Inspect the District Hospital facility card | A visible warning is displayed: "Bed data not updated in the last 12 hours — availability may not be current" |

---

**TC-FIND-04: Search broadens to neighboring district when no result in home district**

| Field | Detail |
|-------|--------|
| Requirement | FR-FIND-07 |
| Priority | Medium |
| Tester | Medical Officer (TST-MO-001) — pre-condition: mark Nephrology as unavailable in all Nalgonda facilities |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Search for "Kidney disease / dialysis" | No suitable facility found in Nalgonda |
| 2 | View results | System broadens search to neighboring districts; results from Hyderabad / Suryapet / Warangal appear; a message is shown: "No suitable facility found in your district. Showing results from nearby districts." |

---

**TC-FIND-05: Staff searches for a specific facility by name**

| Field | Detail |
|-------|--------|
| Requirement | FR-FIND-05 |
| Priority | Medium |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | In Facility Finder, use the "Search by Facility Name" option | Name search field appears |
| 2 | Type "Gandhi Hospital" | Gandhi Hospital Hyderabad (Level 6) appears in results even though it is not the closest facility |

---

**TC-FIND-06: Facility Finder on Android mobile browser**

| Field | Detail |
|-------|--------|
| Requirement | FR-REF-06, NFR: Platform |
| Priority | High |
| Tester | ANM (TST-ANM-001) on Android phone |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Open DHRS on Samsung Android phone in Chrome | Page renders correctly at 360 px width; no horizontal scrolling required |
| 2 | Perform a condition search | Search field is usable with touch input; results display clearly on mobile screen |

---

### Module 3: Patient Registration

**Tester Role:** Medical Officer, ANM

---

**TC-PAT-01: Register a new patient**

| Field | Detail |
|-------|--------|
| Requirement | FR-PAT-01, FR-PAT-03 |
| Priority | Critical |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Navigate to "Register Patient" or initiate from referral creation flow | Patient registration form is displayed |
| 2 | Fill in all mandatory fields: Name (Ramaiah K), Age (45), Sex (Male), Village (Peddavura), Mandal (Miryalaguda), District (Nalgonda), Mobile (Test SIM A) | Fields accept input without errors |
| 3 | Leave Aadhaar and ABHA ID empty (optional fields); submit | Patient record is created; a Patient ID is assigned; confirmation is shown |
| 4 | Leave the Mobile Number field empty and attempt to submit | Validation error: "Mobile number is required" — record is not saved |

---

**TC-PAT-02: Returning patient — auto-populate from existing record**

| Field | Detail |
|-------|--------|
| Requirement | FR-PAT-02 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) — pre-condition: PAT-004 (Anitha M) must already exist in the system |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | In patient registration, enter PAT-004's mobile number (Test SIM D) | System finds an existing record; displays: "Patient found: Anitha M, 34F, Kodad. Do you want to use this record?" |
| 2 | Confirm | Patient demographic details are auto-populated; staff can review and proceed to referral |

---

**TC-PAT-03: Aadhaar number is stored and displayed masked**

| Field | Detail |
|-------|--------|
| Requirement | FR-PAT-04 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Register a patient and enter a test Aadhaar number: 1234 5678 9012 | Registration succeeds |
| 2 | Open the patient record | Aadhaar is displayed as: XXXX XXXX 9012 — only last 4 digits visible |
| 3 | Inspect the browser's network traffic or page source | Full Aadhaar number is not exposed anywhere in the UI, URL, or response |

---

### Module 4: Referral Creation

**Tester Role:** Medical Officer

---

**TC-REF-01: Create a routine referral from Facility Finder**

| Field | Detail |
|-------|--------|
| Requirement | FR-REF-01 through FR-REF-05, BR-02 |
| Priority | Critical |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Use Facility Finder; search "High-risk pregnancy"; select CHC Tandur from results; click "Create Referral" | Referral form opens with CHC Tandur pre-filled as the receiving facility |
| 2 | Select or confirm the patient (PAT-001 or PAT-002) | Patient details appear in the form header |
| 3 | Fill in: Chief Complaint, Clinical Findings, Provisional Diagnosis (select ICD-10: O09 — High risk pregnancy), Urgency = Routine | All fields accept input |
| 4 | Submit the referral | System generates Referral ID in format `TS-PHC-NLG-2026-XXXXXXXX`; confirmation page is shown with the Referral ID prominently displayed |
| 5 | Verify that CHC Tandur's incoming referral dashboard now shows this referral | New referral appears under "Pending Acknowledgement" in the receiving facility dashboard (verify with TST-SPEC-001 or TST-SUPT-001) |

---

**TC-REF-02: Referral ID format validation**

| Field | Detail |
|-------|--------|
| Requirement | FR-REF-03 |
| Priority | High |
| Tester | QA Observer reviewing TC-REF-01 output |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Inspect the Referral ID generated in TC-REF-01 | Format matches: `TS-[FACILITY_CODE]-[YYYY]-[SEQUENCE]` e.g., `TS-PHC-NLG-2026-00000001`; code matches the referring facility code; year is 2026 |

---

**TC-REF-03: Attach a document to a referral**

| Field | Detail |
|-------|--------|
| Requirement | FR-REF-02 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | During referral creation, click "Attach Document" | File upload dialog opens |
| 2 | Upload a valid PDF (size < 10 MB) | File attaches successfully; filename shown in the form |
| 3 | Upload a file larger than 10 MB | System rejects the file: "File size exceeds 10 MB limit." |
| 4 | Submit the referral with the valid attachment | Referral is submitted; receiving facility can view the attached file |

---

**TC-REF-04: Generate and print a referral PDF**

| Field | Detail |
|-------|--------|
| Requirement | FR-REF-04 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | After referral submission, click "Download Referral Summary (PDF)" | PDF is generated; browser initiates download |
| 2 | Open the PDF | PDF contains: Referral ID, patient name, referring facility, receiving facility, diagnosis, urgency, date/time, referring doctor name |
| 3 | Verify PDF is printable on A4 paper | PDF renders cleanly at A4 size |

---

**TC-REF-05: Referral form works on mobile without horizontal scroll**

| Field | Detail |
|-------|--------|
| Requirement | FR-REF-06 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) on Android phone |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Open referral creation on Android Chrome at 360 px screen width | No horizontal scrollbar appears; all fields, buttons, and labels are fully visible without side-scrolling |

---

**TC-REF-06: Emergency urgency referral triggers additional notifications**

| Field | Detail |
|-------|--------|
| Requirement | FR-RCV-NOT-02 |
| Priority | Critical |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Create a referral with Urgency = Emergency; submit | Referral is created |
| 2 | Verify with receiving facility (TST-SUPT-001) | Receiving facility receives: dashboard alert (high priority flag) + SMS to emergency contact |
| 3 | Verify voice call to emergency contact of receiving facility | An automated voice call is placed to the emergency contact number configured for the facility |

---

### Module 5: Staff-Triggered Patient SMS

**Tester Role:** Medical Officer

---

**TC-SMS-01: Staff triggers bilingual patient SMS**

| Field | Detail |
|-------|--------|
| Requirement | FR-SMS-01, FR-SMS-02, FR-SMS-03, BR-03 |
| Priority | Critical |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | After creating a referral (TC-REF-01), click "Send SMS to Patient" | System displays a preview of the SMS message and the patient's registered mobile number |
| 2 | Verify the SMS preview content | SMS contains (in both Telugu and English in the same message): Referral ID, receiving facility name and full address, department to report to (OBG), urgency guidance, facility contact number |
| 3 | Confirm the mobile number is correct; click "Send" | SMS is sent; system shows "SMS Sent Successfully" with timestamp |
| 4 | Verify SMS on Test SIM A | Physical SMS is received on Test SIM A; content matches the preview; Telugu script renders correctly |

---

**TC-SMS-02: Send SMS to alternate number**

| Field | Detail |
|-------|--------|
| Requirement | FR-SMS-04 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | On the "Send SMS to Patient" screen, click "Send to Alternate Number" | Field appears to enter a different mobile number |
| 2 | Enter a test ASHA worker's number (Test SIM 2); click "Send" | SMS is sent to Test SIM 2; the system logs the recipient as the alternate number; SMS log against the referral shows alternate number (masked) |

---

**TC-SMS-03: SMS delivery failure — retry and fallback**

| Field | Detail |
|-------|--------|
| Requirement | FR-SMS-06 |
| Priority | High |
| Tester | QA Observer — pre-condition: configure SMS gateway to return delivery failure for this test |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Trigger an SMS when the gateway is configured to fail | System detects the failure |
| 2 | Observe the screen | System displays: "SMS delivery failed. Would you like to retry, or note this as verbally communicated?" |
| 3 | Click "Retry" | System attempts to resend; gateway error is shown again; option to note as verbal remains |
| 4 | Click "Note as Verbally Communicated" | Status logged in SMS log as "Verbally Communicated"; referral record reflects this |

---

**TC-SMS-04: SMS log recorded against referral**

| Field | Detail |
|-------|--------|
| Requirement | FR-SMS-05 |
| Priority | Medium |
| Tester | QA Observer |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | After TC-SMS-01, navigate to the referral record's activity log | SMS log entry is present showing: Sent At timestamp, recipient number (masked), Status = Sent, Triggered By = TST-MO-001 |

---

### Module 6: Receiving Facility Workflow

**Tester Role:** Receiving Specialist, Medical Superintendent, Counter Staff

---

**TC-RCV-01: Receiving facility views incoming referral dashboard**

| Field | Detail |
|-------|--------|
| Requirement | FR-RCV-01, BR-04 |
| Priority | Critical |
| Tester | Medical Superintendent (TST-SUPT-001) at CHC Tandur |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as Medical Superintendent at CHC Tandur | Dashboard loads; "Incoming Referrals" section is visible |
| 2 | Verify the referral created in TC-REF-01 appears | Referral is listed under "Pending Acknowledgement" with: Referral ID, patient name (or initials for privacy), referring facility, condition, urgency, time received |
| 3 | Verify referrals are categorized | Four tabs or sections visible: Pending Acknowledgement / Accepted / Patient Arrived / Outcome Recorded |

---

**TC-RCV-02: Receiving facility accepts a referral**

| Field | Detail |
|-------|--------|
| Requirement | FR-RCV-02 |
| Priority | Critical |
| Tester | Medical Superintendent (TST-SUPT-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Click on the referral from TC-REF-01; click "Accept" | Status changes to Accepted; referral moves from "Pending Acknowledgement" to "Accepted" |
| 2 | Verify on the referring side (TST-MO-001) | Referring Medical Officer sees status update in their referral history: "Acknowledged by CHC Tandur" |

---

**TC-RCV-03: Receiving facility defers a referral**

| Field | Detail |
|-------|--------|
| Requirement | FR-RCV-02 |
| Priority | High |
| Tester | Medical Superintendent (TST-SUPT-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | For a test referral, click "Defer" | A dialog requires a mandatory reason and an alternate facility suggestion |
| 2 | Try to submit without filling the reason | Validation error: "Reason for deferral is required" |
| 3 | Fill in reason: "OBG specialist on leave"; suggest alternate facility: Area Hospital Suryapet; submit | Referral status changes to Deferred; referring Medical Officer is notified with the reason and alternate suggestion |

---

**TC-RCV-04: Counter staff retrieves referral by Referral ID**

| Field | Detail |
|-------|--------|
| Requirement | FR-RCV-03 |
| Priority | Critical |
| Tester | Counter Staff (TST-FRONT-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as Counter Staff; navigate to "Look Up Referral" | A simple field appears: "Enter Referral ID" |
| 2 | Enter the Referral ID from TC-REF-01 | Patient's referral record is retrieved; patient demographic details, diagnosis, and referring facility information are displayed |
| 3 | Verify the patient registration form is pre-populated | System fills patient name, age, sex, village, mandal, district from the referral record — no re-entry required |

---

**TC-RCV-05: Mark patient arrived**

| Field | Detail |
|-------|--------|
| Requirement | FR-RCV-04 |
| Priority | High |
| Tester | Counter Staff (TST-FRONT-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | On the retrieved referral record, click "Mark Patient Arrived" | Status updates to "Patient Arrived"; timestamp recorded |
| 2 | Verify on referring side (TST-MO-001) | Referring Medical Officer receives an in-app notification: "Patient [Name] has arrived at CHC Tandur" |

---

**TC-RCV-06: Record clinical outcome**

| Field | Detail |
|-------|--------|
| Requirement | FR-RCV-05 |
| Priority | High |
| Tester | Receiving Specialist (TST-SPEC-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Open the accepted referral; click "Record Outcome" | Outcome form is shown: Confirmed Diagnosis, Treatment Summary, Outcome Type (dropdown) |
| 2 | Select Outcome Type = "Treated and Discharged"; fill diagnosis and summary; submit | Referral status changes to "Outcome Recorded"; all fields saved |
| 3 | Verify on referring side (TST-MO-001) | Outcome is visible in the referring doctor's referral history |

---

**TC-RCV-07: Escalation to DHO when Emergency referral is unacknowledged for 15 minutes**

| Field | Detail |
|-------|--------|
| Requirement | FR-RCV-NOT-03 |
| Priority | High |
| Tester | QA Observer — pre-condition: create an Emergency referral and do not acknowledge it |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Create an Emergency referral to a test facility; do not acknowledge for 16 minutes | — |
| 2 | Check DHO account (TST-DHO-001) at 16-minute mark | DHO receives an escalation SMS and in-app notification: "Emergency referral [ID] from PHC Miryalaguda to [Facility] has not been acknowledged after 15 minutes." |

---

### Module 7: Facility Registry and Data Management

**Tester Role:** Facility Data Administrator, System Administrator

---

**TC-FAC-01: Manual bed availability update**

| Field | Detail |
|-------|--------|
| Requirement | FR-FAC-02, BR-06 |
| Priority | Critical |
| Tester | Facility Data Administrator (TST-FDA-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as Facility Data Administrator; navigate to "Update Facility Status" | Facility status page loads showing the current bed summary for District Hospital Nalgonda |
| 2 | Enter: Total Beds = 300, Currently Occupied = 240; click Save | System calculates and displays: Available Beds = 60; change is saved with timestamp and user ID (TST-FDA-001) |
| 3 | Navigate to Facility Finder (as Medical Officer in a new tab) and search for a condition matching this facility | Facility Finder shows: Available Beds = 60 for District Hospital Nalgonda |

---

**TC-FAC-02: Mark a specialty as temporarily unavailable**

| Field | Detail |
|-------|--------|
| Requirement | FR-FAC-06 |
| Priority | High |
| Tester | Facility Data Administrator (TST-FDA-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | In "Update Facility Status", locate the Orthopaedics specialty for District Hospital Nalgonda; click "Mark Unavailable" | A dialog appears requesting: Reason and Expected Restoration Date |
| 2 | Enter Reason: "Specialist on leave"; Expected Restoration Date: 2026-07-05; save | Orthopaedics is marked Unavailable for this facility |
| 3 | In Facility Finder, search for "Fracture / Orthopaedics" | District Hospital Nalgonda does NOT appear in results (Orthopaedics is unavailable); the Area Hospital Suryapet appears instead |

---

**TC-FAC-03: Bulk facility data import — valid file**

| Field | Detail |
|-------|--------|
| Requirement | FR-FAC-03, FR-FAC-04, BR-06 |
| Priority | High |
| Tester | System Administrator (TST-SA-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as System Admin; navigate to "Import Facility Data" | Import page loads with option to download the Excel template |
| 2 | Download the Excel template | Template downloads with column headers: Facility Name, Tier, District, Mandal, Address, GPS Lat, GPS Long, Specialties, Bed Count, Contact Number, Emergency Contact |
| 3 | Upload the prepared test import file (20 rows: 15 valid, 3 missing mandatory fields, 1 invalid tier, 1 invalid GPS) | System runs validation; import does NOT complete yet |
| 4 | Review the validation summary | System shows: 15 rows ready to import; 5 rows flagged with errors. Error details per row: Row 16 — Missing District; Row 17 — Missing Tier; Row 18 — Missing Facility Name; Row 19 — Unrecognized Tier value "Level 7"; Row 20 — Invalid GPS format |
| 5 | Click "Confirm Import (15 valid rows)" | 15 facilities are loaded into the registry; error rows are not imported; import log entry is created with: file name, imported by, timestamp, 15 imported, 5 errors |

---

**TC-FAC-04: Audit log for facility data changes**

| Field | Detail |
|-------|--------|
| Requirement | FR-FAC-08 |
| Priority | High |
| Tester | System Administrator (TST-SA-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | After TC-FAC-01 and TC-FAC-02, navigate to the Facility Audit Log | Audit log is accessible to State Admin |
| 2 | Filter by Facility = District Hospital Nalgonda | Log shows entries for: bed update (by TST-FDA-001, with timestamp) and specialty status change (by TST-FDA-001, with timestamp and reason) |

---

**TC-FAC-05: Add a new facility via State Admin**

| Field | Detail |
|-------|--------|
| Requirement | FR-FAC-07 |
| Priority | Medium |
| Tester | System Administrator (TST-SA-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Navigate to Facility Registry → Add New Facility | Facility creation form displays all required fields |
| 2 | Fill in all details for a new test facility; submit | Facility is added to the registry and immediately available in the Facility Finder if matching conditions are searched |

---

### Module 8: Ambulance and Transport Coordination

**Tester Role:** Medical Officer

---

**TC-AMB-01: Request 108 ambulance for an Emergency referral**

| Field | Detail |
|-------|--------|
| Requirement | FR-AMB-01, FR-AMB-02, FR-AMB-03 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) — pre-condition: 108 sandbox/mock API is active |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Create a referral with Urgency = Emergency; on the referral page, click "Request 108 Ambulance" | System sends a dispatch request to the 108 API with: patient's current facility address, destination facility address, patient name, and Referral ID |
| 2 | Observe the referral tracking panel | Ambulance status is displayed: Requested → (mock) Dispatched |
| 3 | Verify all required data was passed to the API | API call log (visible to QA) shows: pickup point = PHC Miryalaguda address, destination = receiving facility address, patient name and Referral ID included |

---

**TC-AMB-02: 108 API unavailable — fallback helpline displayed**

| Field | Detail |
|-------|--------|
| Requirement | FR-AMB-04 |
| Priority | High |
| Tester | QA Observer — pre-condition: disable the 108 mock API |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Attempt to click "Request 108 Ambulance" when the API is unavailable | System cannot reach the API |
| 2 | Observe the screen | System displays prominently: "108 service is currently unavailable. Please call 108 directly: [helpline number]" — the "Request" button is replaced by this message |

---

### Module 9: eSanjeevani Teleconsultation Integration

**Tester Role:** Medical Officer

---

**TC-ESJ-01: Launch teleconsultation before creating a referral**

| Field | Detail |
|-------|--------|
| Requirement | FR-ESJ-01, FR-ESJ-02 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) — pre-condition: eSanjeevani sandbox available |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | With a patient record open, click "Consult Specialist First (Teleconsult)" | System prompts: "Would you like to attempt a teleconsultation before creating a physical referral?" — "Yes, launch teleconsult" button is shown |
| 2 | Click "Yes, launch teleconsult" | eSanjeevani session is launched (in a new tab or embedded frame); session connects to an available specialist in the sandbox |

---

**TC-ESJ-02: Convert a teleconsultation to a referral**

| Field | Detail |
|-------|--------|
| Requirement | FR-ESJ-03 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | After the teleconsultation (from TC-ESJ-01), the specialist advises a physical referral; click "Convert to Referral" | Referral creation form opens |
| 2 | Verify the form content | Teleconsultation notes, specialist's recommendation, and any diagnosis discussed are pre-populated in the Clinical Findings and Chief Complaint fields |
| 3 | Complete and submit the referral | Referral is submitted; referral record indicates it was preceded by a teleconsultation |

---

**TC-ESJ-03: Teleconsultation closed without referral**

| Field | Detail |
|-------|--------|
| Requirement | FR-ESJ-04 |
| Priority | Medium |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Complete a teleconsultation where the specialist resolves the case remotely; click "Close Encounter (No Referral Needed)" | Outcome notes dialog appears |
| 2 | Enter outcome notes; submit | The encounter is logged in the system with outcome notes; no referral is created; encounter is visible in the doctor's activity log |

---

### Module 10: Analytics and Reporting

**Tester Role:** Medical Officer, DHO, System Admin

---

**TC-RPT-01: Doctor views personal referral history**

| Field | Detail |
|-------|--------|
| Requirement | FR-RPT-01 |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Navigate to "My Referrals" | A list of all referrals created by TST-MO-001 is shown |
| 2 | Verify columns shown | Referral ID, Patient Name, Date, Receiving Facility, Urgency, Status, Outcome (if recorded), Time to Acknowledgement |
| 3 | Click on a referral | Full referral detail view opens including complete audit trail of status changes |

---

**TC-RPT-02: DHO views district analytics dashboard**

| Field | Detail |
|-------|--------|
| Requirement | FR-RPT-02 |
| Priority | High |
| Tester | District Health Officer (TST-DHO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as DHO; navigate to the DHO Analytics Dashboard | Dashboard loads with district-level data |
| 2 | Verify metrics displayed | Referrals by facility, referrals by specialty, referrals by condition category, urgency distribution, acceptance/deferral/redirect rates |
| 3 | Apply a date range filter (e.g., last 7 days) | Data filters correctly; charts and numbers update |
| 4 | Click "Export to Excel" | Excel file is downloaded with data matching the dashboard view |
| 5 | Click "Export to PDF" | PDF is generated and downloaded |

---

**TC-RPT-03: State Admin views state-wide analytics**

| Field | Detail |
|-------|--------|
| Requirement | FR-RPT-03, FR-RPT-04, FR-RPT-05 |
| Priority | High |
| Tester | System Admin (TST-SA-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Log in as State Admin; navigate to State Analytics | State dashboard loads |
| 2 | Verify metrics shown | State-wide referral volumes by district and tier, inter-tier referral flow, top 10 conditions driving referrals, facilities with stale bed data, outcome summary (% Discharged, Admitted, Referred Further, Deceased), average time to acknowledgement and arrival |

---

### Module 11: Non-Functional and Cross-Cutting Tests

---

**TC-NFR-01: Performance — Facility Finder returns results within 3 seconds**

| Field | Detail |
|-------|--------|
| Requirement | NFR: Performance |
| Priority | High |
| Tester | QA Observer |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Perform a Facility Finder search on a broadband connection | Results appear within 3 seconds; measured from click to result display |
| 2 | Perform the same search on a simulated 4G connection (throttled in DevTools) | Results appear within 3 seconds on 4G |

---

**TC-NFR-02: Offline form composition and queued submission**

| Field | Detail |
|-------|--------|
| Requirement | BR-11, NFR: Low-Connectivity / Offline |
| Priority | High |
| Tester | Medical Officer (TST-MO-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Open the referral creation form with internet connected; then disable the network connection (simulate offline) | — |
| 2 | Fill in all referral form fields while offline; click Submit | System detects offline state; displays: "You are offline. Your referral has been saved and will be submitted when connectivity is restored." A client-side Referral ID is assigned. |
| 3 | Re-enable network connection | System automatically detects connectivity and submits the queued referral |
| 4 | Verify the referral appears in the system | Referral is received by the system; confirmed with a final Referral ID; receiving facility is notified |

---

**TC-NFR-03: Telugu language UI toggle**

| Field | Detail |
|-------|--------|
| Requirement | NFR: Language |
| Priority | High |
| Tester | ANM (TST-ANM-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | On any page, switch the language toggle from English to Telugu | All navigation labels, button text, form labels, placeholder text, and system messages render in Telugu script |
| 2 | Perform a Facility Finder search in Telugu | Search functions correctly; results display in Telugu |
| 3 | Switch back to English | UI reverts to English without page reload; all functionality remains intact |

---

**TC-NFR-04: Accessibility — touch target size**

| Field | Detail |
|-------|--------|
| Requirement | NFR: Accessibility (GIGW v2.0) |
| Priority | Medium |
| Tester | QA Observer on Android phone |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Inspect all interactive buttons and links on the Referral Creation form using browser DevTools | All interactive elements measure at minimum 44 × 44 pixels |

---

**TC-NFR-05: Audit trail — referral creation is logged**

| Field | Detail |
|-------|--------|
| Requirement | NFR: Audit Trail |
| Priority | High |
| Tester | System Admin (TST-SA-001) |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | After TC-REF-01, access the system audit log (State Admin only) | An audit entry exists for the referral creation: timestamp, user ID (TST-MO-001), role (Medical Officer), action (Referral Created), Referral ID, IP address of the client |

---

**TC-NFR-06: PII is not exposed in URLs or server logs**

| Field | Detail |
|-------|--------|
| Requirement | NFR: Security |
| Priority | High |
| Tester | QA Observer |

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Perform patient registration and referral creation; monitor the browser address bar at each step | Patient name, mobile number, Aadhaar, or other PII does not appear in any URL |
| 2 | Review server access logs (with IT/NIC support) | No PII appears in query strings or server log entries |

---

## 9. End-to-End Workflow Tests

These tests validate complete real-world workflows as described in BRD Section 12. Each E2E test must be executed sequentially with real testers playing each role.

---

**E2E-01: Routine Referral with Patient SMS (BRD Workflow 2)**

**Roles involved:** Medical Officer, Counter Staff, Receiving Specialist

| Step | Actor | Action | Expected Result |
|------|-------|--------|----------------|
| 1 | Medical Officer | Log in; use Facility Finder to search "Orthopaedics" | Results show facilities with active Orthopaedics |
| 2 | Medical Officer | Register new patient PAT-003 (Srinivas R, 62M); select Area Hospital Suryapet; click Create Referral | Referral form pre-filled |
| 3 | Medical Officer | Fill clinical details; Urgency = Routine; Submit | Referral ID generated; receiving facility notified |
| 4 | Medical Officer | Click "Send SMS to Patient"; confirm PAT-003's number; send | SMS received on Test SIM C with Referral ID, facility address, Ortho department, contact number in Telugu + English |
| 5 | Medical Superintendent (Suryapet) | Log in; view incoming referrals dashboard | New referral from PHC Miryalaguda appears under "Pending Acknowledgement" |
| 6 | Medical Superintendent | Accept the referral | Status changes to Accepted; Medical Officer sees acknowledgement in their referral history |
| 7 | Counter Staff (Suryapet) | Log in; enter Referral ID in "Look Up Referral" | Patient record retrieved; OPD form pre-populated |
| 8 | Counter Staff | Click "Mark Patient Arrived" | Medical Officer receives in-app notification: "Patient Srinivas R has arrived" |
| 9 | Receiving Specialist (Ortho) | Log in; open the referral; record outcome: "Treated and Discharged" | Outcome recorded; Medical Officer can see outcome in referral history |

**Pass Criteria:** All 9 steps complete without error; all notifications received as expected; no data re-entry required at receiving facility.

---

**E2E-02: Emergency Referral with 108 Ambulance (BRD Workflow 3)**

**Roles involved:** Medical Officer, Medical Superintendent, DHO

| Step | Actor | Action | Expected Result |
|------|-------|--------|----------------|
| 1 | Medical Officer | Register patient; use Facility Finder for "Trauma / Major Injury" | Results show facilities with Surgery + emergency capacity |
| 2 | Medical Officer | Create referral; Urgency = Emergency; submit | Referral created; receiving facility gets dashboard alert (high priority), SMS, and voice call |
| 3 | Medical Officer | Click "Request 108 Ambulance" | Dispatch request sent to 108 mock API; ambulance status appears: Requested |
| 4 | Medical Officer | Click "Send SMS to Patient"; send to family member's number | Family receives bilingual SMS with facility details |
| 5 | Medical Superintendent | Do NOT acknowledge for 16 minutes | — |
| 6 | DHO | Check notifications | DHO receives escalation SMS and in-app alert about unacknowledged Emergency referral at 15-minute mark |
| 7 | Medical Superintendent | Accept the referral | Status updates; DHO escalation is noted as resolved in the log |

**Pass Criteria:** Emergency notifications triggered correctly; voice call placed; 108 ambulance request sent; escalation to DHO triggered within 15 minutes.

---

**E2E-03: Teleconsultation Converting to Referral (BRD Workflow 4)**

**Roles involved:** Medical Officer

| Step | Actor | Action | Expected Result |
|------|-------|--------|----------------|
| 1 | Medical Officer | Register a patient; click "Consult Specialist First (Teleconsult)" | eSanjeevani session launches |
| 2 | Medical Officer | Complete the teleconsult (mock); specialist advises biopsy; click "Convert to Referral" | Referral form opens with teleconsult notes pre-populated |
| 3 | Medical Officer | Review pre-filled content; select facility; submit | Referral submitted; record shows it originated from a teleconsultation |

**Pass Criteria:** Teleconsult notes pre-populate the referral form; referral record links to the teleconsult session.

---

**E2E-04: Facility Data Update and Immediate Reflection in Finder (BRD Workflow 5)**

**Roles involved:** Facility Data Administrator, Medical Officer

| Step | Actor | Action | Expected Result |
|------|-------|--------|----------------|
| 1 | Facility Data Admin | Log in; update District Hospital Nalgonda beds: Occupied = 295 of 300 | Available beds = 5 saved; audit log updated |
| 2 | Facility Data Admin | Mark Cardiology as Unavailable; Reason: specialist at conference; until 2026-07-02 | Cardiology marked unavailable for this facility |
| 3 | Medical Officer | Log in; search Facility Finder for "Chest pain / Cardiology" | District Hospital Nalgonda does NOT appear (Cardiology unavailable); other facilities with active Cardiology appear |
| 4 | Medical Officer | Search Facility Finder for a general surgery condition | District Hospital Nalgonda appears with Available Beds = 5 displayed |

**Pass Criteria:** Facility Finder reflects bed availability and specialty status changes immediately after admin update.

---

## 10. Defect Management

### Defect Severity Definitions

| Severity | Definition | Resolution Target |
|----------|------------|-------------------|
| **Critical / Blocker** | Core clinical workflow is completely broken; system cannot be used for its primary purpose | Fix before UAT can continue; retest within 24 hours |
| **High** | A significant feature is broken or produces incorrect output; no acceptable workaround | Fix before UAT sign-off; retest within 48 hours |
| **Medium** | Feature is impaired but a workaround exists; or an edge case fails | Fix before go-live; may be deferred if agreed by UAT Lead |
| **Low** | Minor cosmetic issue, wording error, minor UI inconsistency | Log and fix post go-live; does not block sign-off |

### Defect Report Template

Each defect reported during UAT should include:

| Field | Content |
|-------|---------|
| Defect ID | Auto-assigned by tracking tool |
| Test Case ID | e.g., TC-REF-01 |
| Step Number | Step where failure occurred |
| Summary | One-line description of the defect |
| Description | Detailed description of what happened |
| Expected Result | What the system should have done |
| Actual Result | What the system actually did |
| Severity | Critical / High / Medium / Low |
| Reproducible? | Yes / No / Intermittent |
| Screenshot / Video | Attached |
| Reported By | Tester name and role |
| Date Reported | |
| Assigned To | Development team |
| Status | Open / In Fix / Fixed / Retesting / Closed |

---

## 11. UAT Sign-Off

### Sign-Off Conditions

UAT is considered complete and the system is cleared for pilot go-live when:

1. All exit criteria in Section 5 are met
2. All participating UAT testers have signed their module sign-off
3. The UAT Lead confirms all open defects are triaged and acceptable for go-live
4. The Program Director / Department representative approves the final UAT report

### Module Sign-Off Table

| Module | UAT Tester | Role | Result (Pass / Pass with Observations / Fail) | Date | Signature |
|--------|-----------|------|----------------------------------------------|------|-----------|
| Authentication | | System Admin | | | |
| Facility Finder | | Medical Officer | | | |
| Patient Registration | | Medical Officer | | | |
| Referral Creation | | Medical Officer | | | |
| Patient SMS | | Medical Officer | | | |
| Receiving Workflow | | Medical Superintendent | | | |
| Facility Data Management | | Facility Data Admin | | | |
| Ambulance Integration | | Medical Officer | | | |
| eSanjeevani Integration | | Medical Officer | | | |
| Analytics and Reporting | | District Health Officer | | | |
| Non-Functional | | QA Observer | | | |

### Final UAT Sign-Off

| Signatory | Name | Role | Date | Signature |
|-----------|------|------|------|-----------|
| UAT Lead | | Program Management | | |
| Clinical Lead | | Senior Medical Officer / CMO | | |
| Technical Lead | | IT / NIC Representative | | |
| Program Director | | Department of Health, Telangana | | |

---

## 12. Appendix: Test Case Quick Reference

| Test Case ID | Module | Description | Priority |
|--------------|--------|-------------|----------|
| TC-AUTH-01 | Authentication | Login with valid mobile + OTP | Critical |
| TC-AUTH-02 | Authentication | OTP expiry enforcement | High |
| TC-AUTH-03 | Authentication | OTP rate limit (3 per hour) | High |
| TC-AUTH-04 | Authentication | Unregistered mobile blocked | High |
| TC-AUTH-05 | Authentication | Session timeout after 30 min | High |
| TC-AUTH-06 | Authentication | ANM cannot access admin functions | High |
| TC-AUTH-07 | Authentication | System Admin creates new user | High |
| TC-FIND-01 | Facility Finder | Condition search returns ranked results | Critical |
| TC-FIND-02 | Facility Finder | Free-text symptom search | High |
| TC-FIND-03 | Facility Finder | Stale bed data warning displayed | High |
| TC-FIND-04 | Facility Finder | Broadens to neighboring district | Medium |
| TC-FIND-05 | Facility Finder | Search specific facility by name | Medium |
| TC-FIND-06 | Facility Finder | Mobile browser usability | High |
| TC-PAT-01 | Patient Registration | Register new patient | Critical |
| TC-PAT-02 | Patient Registration | Returning patient auto-populate | High |
| TC-PAT-03 | Patient Registration | Aadhaar masked in display | High |
| TC-REF-01 | Referral Creation | Create routine referral | Critical |
| TC-REF-02 | Referral Creation | Referral ID format validation | High |
| TC-REF-03 | Referral Creation | Attach document to referral | High |
| TC-REF-04 | Referral Creation | Generate and print PDF | High |
| TC-REF-05 | Referral Creation | Mobile form no horizontal scroll | High |
| TC-REF-06 | Referral Creation | Emergency referral notifications | Critical |
| TC-SMS-01 | Patient SMS | Staff triggers bilingual SMS | Critical |
| TC-SMS-02 | Patient SMS | Send to alternate number | High |
| TC-SMS-03 | Patient SMS | Delivery failure retry/fallback | High |
| TC-SMS-04 | Patient SMS | SMS log recorded on referral | Medium |
| TC-RCV-01 | Receiving Workflow | Dashboard shows incoming referrals | Critical |
| TC-RCV-02 | Receiving Workflow | Accept a referral | Critical |
| TC-RCV-03 | Receiving Workflow | Defer referral with reason | High |
| TC-RCV-04 | Receiving Workflow | Counter staff retrieves by Referral ID | Critical |
| TC-RCV-05 | Receiving Workflow | Mark patient arrived | High |
| TC-RCV-06 | Receiving Workflow | Record clinical outcome | High |
| TC-RCV-07 | Receiving Workflow | DHO escalation for unacknowledged Emergency | High |
| TC-FAC-01 | Facility Data | Manual bed update | Critical |
| TC-FAC-02 | Facility Data | Mark specialty unavailable | High |
| TC-FAC-03 | Facility Data | Bulk import with validation | High |
| TC-FAC-04 | Facility Data | Audit log for changes | High |
| TC-FAC-05 | Facility Data | Add new facility (State Admin) | Medium |
| TC-AMB-01 | Ambulance | 108 dispatch request | High |
| TC-AMB-02 | Ambulance | 108 API unavailable fallback | High |
| TC-ESJ-01 | eSanjeevani | Launch teleconsultation | High |
| TC-ESJ-02 | eSanjeevani | Convert teleconsult to referral | High |
| TC-ESJ-03 | eSanjeevani | Close teleconsult without referral | Medium |
| TC-RPT-01 | Analytics | Doctor views personal referral history | High |
| TC-RPT-02 | Analytics | DHO district dashboard and export | High |
| TC-RPT-03 | Analytics | State Admin views state-wide analytics | High |
| TC-NFR-01 | Non-Functional | Facility Finder returns results ≤ 3 seconds | High |
| TC-NFR-02 | Non-Functional | Offline form composition and queue | High |
| TC-NFR-03 | Non-Functional | Telugu UI toggle | High |
| TC-NFR-04 | Non-Functional | Touch target size ≥ 44×44 px | Medium |
| TC-NFR-05 | Non-Functional | Audit trail for referral creation | High |
| TC-NFR-06 | Non-Functional | PII not in URLs or server logs | High |
| E2E-01 | End-to-End | Routine referral full workflow | Critical |
| E2E-02 | End-to-End | Emergency referral with ambulance | Critical |
| E2E-03 | End-to-End | Teleconsultation converting to referral | High |
| E2E-04 | End-to-End | Facility data update reflected in Finder | High |

**Total Test Cases: 56**
- Critical: 11
- High: 36
- Medium: 9

---

*End of Document*

---

*This UAT document is prepared based on BRD v1.2 for the Digital Hospital Referral System. It is intended for review by the Department of Health, Medical and Family Welfare, Government of Telangana, and the UAT team prior to pilot deployment.*
