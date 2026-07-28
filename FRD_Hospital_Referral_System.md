# Functional Requirements Document (FRD)
## Digital Hospital Referral System (DHRS)
### Telangana State Government Health Facilities

---

**Document Version:** 1.0
**Date:** June 29, 2026
**Status:** Draft for Review
**Parent Document:** BRD v1.2 — Digital Hospital Referral System
**Prepared For:** Department of Health, Medical and Family Welfare, Telangana

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-06-29 | Draft | Initial FRD derived from BRD v1.2 |

---

## Table of Contents

1. [Purpose and Scope](#1-purpose-and-scope)
2. [System Context and Access Model](#2-system-context-and-access-model)
3. [User Roles and Permissions Matrix](#3-user-roles-and-permissions-matrix)
4. [Module 1 — Authentication and User Management](#4-module-1--authentication-and-user-management)
5. [Module 2 — Facility Finder (Core Feature)](#5-module-2--facility-finder-core-feature)
6. [Module 3 — Patient Registration](#6-module-3--patient-registration)
7. [Module 4 — Referral Creation and Management](#7-module-4--referral-creation-and-management)
8. [Module 5 — Staff-Triggered Patient SMS](#8-module-5--staff-triggered-patient-sms)
9. [Module 6 — Receiving Facility Workflow](#9-module-6--receiving-facility-workflow)
10. [Module 7 — Facility Registry and Capacity Management](#10-module-7--facility-registry-and-capacity-management)
11. [Module 8 — Ambulance Coordination (108 Integration)](#11-module-8--ambulance-coordination-108-integration)
12. [Module 9 — Teleconsultation Integration (eSanjeevani)](#12-module-9--teleconsultation-integration-esanjeevani)
13. [Module 10 — Notifications and Alerts](#13-module-10--notifications-and-alerts)
14. [Module 11 — Analytics and Reporting](#14-module-11--analytics-and-reporting)
15. [Module 12 — System Administration](#15-module-12--system-administration)
16. [Cross-Cutting Concerns](#16-cross-cutting-concerns)
17. [Screen Inventory](#17-screen-inventory)
18. [Use Case Summary](#18-use-case-summary)
19. [Traceability Matrix (FRD to BRD)](#19-traceability-matrix-frd-to-brd)

---

## 1. Purpose and Scope

This Functional Requirements Document (FRD) defines the detailed functional behaviour of the **Digital Hospital Referral System (DHRS)** — what the system does, how each feature works, what inputs it accepts, what outputs it produces, and how it responds to user actions and system events.

This document is derived from BRD version 1.2. It is intended for use by:
- Solution architects and developers building the system
- UI/UX designers designing the screens
- QA engineers writing test cases
- Project managers and business analysts validating scope

### What This Document Covers

The DHRS is a **web-based application** for healthcare staff at all tiers of Telangana's government health facilities. It has two primary functions:

1. **Facility Finder** — Help a healthcare worker identify the best nearby government facility to which a patient should be referred, based on the patient's condition, required specialty, location, and facility capacity.
2. **Digital Referral and Communication** — Create a structured digital referral, notify the receiving facility automatically, and allow the healthcare worker to trigger an SMS to the patient or their family with referral details.

### What This Document Does Not Cover

- Patient-facing portal or mobile application (out of scope for Phase 1)
- Private hospital workflows
- Insurance, billing, or claims processing
- Full Electronic Health Records (EHR)
- eSanjeevani platform internals (integrated via API only)
- Infrastructure and deployment specifications (covered in Technical Architecture Document)

---

## 2. System Context and Access Model

### Who Uses the System

Only **registered healthcare staff** access the DHRS web application. All access is browser-based (desktop or mobile browser). There is no native mobile app in Phase 1.

| User Type | Device Context |
|-----------|----------------|
| ANM / ASHA | Personal Android phone — mobile browser |
| PHC Medical Officer | Facility desktop or personal Android phone |
| CHC / Hospital Specialist | Facility desktop or tablet |
| Counter / Front Desk Staff | Facility desktop |
| Facility Data Administrator | Facility desktop |
| Medical Superintendent | Facility desktop or personal phone |
| District Health Officer | Office desktop or laptop |
| State Admin / System Admin | Office desktop |

### Patient Interaction — SMS Only

Patients do not log in. They receive information only via **SMS triggered by a healthcare staff member** after a referral is created. The SMS is bilingual (Telugu + English).

### System Boundaries

```
┌─────────────────────────────────────────────────────────────────┐
│                    DHRS Web Application                         │
│                                                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │
│  │ Facility │  │ Referral │  │ Receiving│  │  Analytics   │   │
│  │  Finder  │  │ Creation │  │Dashboard │  │  Dashboard   │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────┘   │
│                                                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │
│  │ Patient  │  │ Facility │  │   User   │  │   System     │   │
│  │  Reg.    │  │ Registry │  │  Mgmt.   │  │   Admin      │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────┘   │
└───────────────────┬─────────────────────────────────────────────┘
                    │ Integrates with
        ┌───────────┼───────────────┐
        ▼           ▼               ▼
  SMS Gateway   108 Ambulance   eSanjeevani
  (Patient +    (GVK EMRI)      (Teleconsult)
   Facility
   Alerts)
```

---

## 3. User Roles and Permissions Matrix

Every user is assigned exactly one role. The role is set by a System Administrator or District Admin at the time of user registration.

### Role Definitions

| Role Code | Role Name | Typical User |
|-----------|-----------|-------------|
| ASHA | ANM / ASHA / Paramedic | ANM at Sub-Center, ASHA worker |
| MO | Medical Officer | PHC / CHC Doctor |
| SPEC | Receiving Specialist | Specialist at CHC / AH / DH / TH |
| COUNTER | Counter / Front Desk Staff | OPD counter at receiving facility |
| FDA | Facility Data Administrator | Administrative staff at any facility |
| SUPT | Medical Superintendent | Head of facility |
| DHO | District Health Officer | District-level admin |
| SADMIN | State / System Administrator | State IT / NIC admin |

### Permissions Matrix

| Feature / Action | ASHA | MO | SPEC | COUNTER | FDA | SUPT | DHO | SADMIN |
|------------------|------|----|------|---------|-----|------|-----|--------|
| Login (Mobile + OTP) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Use Facility Finder | ✓ | ✓ | — | — | — | — | — | ✓ |
| Register Patient | ✓ | ✓ | — | ✓ | — | — | — | ✓ |
| Create Referral | ✓ | ✓ | — | — | — | — | — | ✓ |
| Trigger Patient SMS | ✓ | ✓ | — | — | — | — | — | ✓ |
| View Own Referral History | ✓ | ✓ | — | — | — | — | — | ✓ |
| View Incoming Referrals (own facility) | — | — | ✓ | ✓ | — | ✓ | — | ✓ |
| Accept / Defer / Redirect Referral | — | — | ✓ | — | — | ✓ | — | ✓ |
| Mark Patient Arrived | — | — | ✓ | ✓ | — | ✓ | — | ✓ |
| Record Referral Outcome | — | — | ✓ | — | — | ✓ | — | ✓ |
| Look Up Referral by ID (OPD counter) | — | — | — | ✓ | — | — | — | ✓ |
| Update Bed Availability | — | — | — | — | ✓ | ✓ | — | ✓ |
| Manage Specialty Status (active/inactive) | — | — | — | — | ✓ | ✓ | — | ✓ |
| Import Facility Data (bulk) | — | — | — | — | ✓ | — | — | ✓ |
| View District Analytics Dashboard | — | — | — | — | — | — | ✓ | ✓ |
| View State Analytics Dashboard | — | — | — | — | — | — | — | ✓ |
| Manage Users (create, edit, deactivate) | — | — | — | — | — | — | ✓ | ✓ |
| Manage Facility Registry | — | — | — | — | — | — | — | ✓ |
| Manage Condition–Specialty Mapping | — | — | — | — | — | — | — | ✓ |
| Request 108 Ambulance | ✓ | ✓ | — | — | — | — | — | ✓ |

> **Scope restriction:** Users with roles ASHA, MO, SPEC, COUNTER, FDA, and SUPT can only access data belonging to the facility (or facilities) they are assigned to. DHO can access data for all facilities in their district. SADMIN has no facility restriction.

---

## 4. Module 1 — Authentication and User Management

### 4.1 Login — Mobile Number + OTP

#### Description
All users log in using their registered mobile number and a one-time password (OTP) sent to that number via SMS. This is the only authentication method in Phase 1.

#### Preconditions
- User's mobile number has been registered in the system by a System Admin or DHO.
- User has a mobile phone capable of receiving SMS.

#### Flow

```
1. User opens DHRS in a browser
2. Login page is displayed with a "Mobile Number" input field
3. User enters their 10-digit mobile number and clicks "Send OTP"
4. System validates:
   a. Mobile number is exactly 10 digits, numeric
   b. Mobile number exists in the User registry and the account is Active
   c. Rate limit not exceeded (max 3 OTP requests per number per hour)
5. If valid: System generates a 6-digit OTP, stores it with a 5-minute expiry, and dispatches it via SMS
6. User enters the OTP on the verification screen and clicks "Verify"
7. System validates:
   a. OTP matches the stored value
   b. OTP has not expired
   c. Not more than 3 failed attempts on this OTP (if so, invalidate OTP)
8. If valid: Session is created; user is redirected to their role-appropriate home dashboard
9. If invalid: Error message displayed; user may request a new OTP
```

#### Validations and Error States

| Condition | System Response |
|-----------|-----------------|
| Mobile number not found in system | "This number is not registered. Please contact your District Admin." |
| Account is inactive | "Your account has been deactivated. Contact your District Admin." |
| Rate limit exceeded (3 OTP requests/hour) | "Too many OTP requests. Please try again after [time]." |
| OTP expired (> 5 minutes) | "OTP has expired. Please request a new one." |
| OTP incorrect (< 3 attempts) | "Incorrect OTP. [N] attempts remaining." |
| OTP incorrect (3rd failed attempt) | "OTP invalidated. Please request a new OTP." |
| SMS delivery failed | System retries once; if still failed, shows: "OTP could not be sent. Please check your number or contact admin." |

#### Session Management
- Session remains active for **30 minutes of inactivity**, then auto-expires.
- On session expiry, user is redirected to the login page. Any unsaved referral form data in progress is preserved in browser local storage.
- User can manually log out at any time via the top navigation.

---

### 4.2 User Registration (by Admin)

#### Description
Healthcare staff cannot self-register. A System Admin or DHO creates user accounts through the admin panel.

#### Flow

```
1. Admin navigates to User Management → Add New User
2. Admin enters:
   - Full Name
   - Mobile Number (10 digits, unique in the system)
   - Role (dropdown: ASHA / MO / SPEC / COUNTER / FDA / SUPT / DHO / SADMIN)
   - Assigned Facility (searchable dropdown from facility registry; required for all roles except DHO and SADMIN)
   - District (auto-filled from facility; for DHO, manually selected)
3. System validates:
   - Mobile number is not already registered
   - All mandatory fields are filled
4. Admin saves → System creates the user record (Active by default)
5. System sends a welcome SMS to the user's mobile:
   "You have been registered on DHRS. Log in at [URL] using your mobile number [XXXXX] and OTP."
```

#### Validations

| Condition | System Response |
|-----------|-----------------|
| Mobile number already exists | "This mobile number is already registered to [Name] at [Facility]." |
| Facility not selected (for non-DHO/SADMIN) | "Please select an assigned facility." |
| Invalid mobile number format | "Enter a valid 10-digit mobile number." |

---

### 4.3 User Management Operations

| Operation | Who Can Perform | Behaviour |
|-----------|-----------------|-----------|
| Edit user name or role | SADMIN, DHO (for own district) | Updates the record; logs the change |
| Deactivate user | SADMIN, DHO (for own district) | Sets Is Active = false; user cannot log in; existing referral records are preserved |
| Reactivate user | SADMIN, DHO | Sets Is Active = true |
| Change assigned facility | SADMIN | Updates facility link; logs the change |
| View all users | SADMIN | Filterable by district, facility, role, active status |
| View district users | DHO | Filtered to their district only |
| Reset / resend welcome SMS | SADMIN, DHO | Re-sends the welcome SMS to the registered number |

---

## 5. Module 2 — Facility Finder (Core Feature)

### 5.1 Purpose

The Facility Finder is the primary tool of the DHRS. It answers the question: *"Given this patient's condition and their location, which nearby government facility is best equipped to treat them?"*

It is accessible from:
- The main navigation (standalone lookup — no referral created)
- The "Create Referral" flow (pre-populates referral with the selected facility)

---

### 5.2 Facility Search Flow

#### Preconditions
- User is logged in with role ASHA, MO, or SADMIN.
- Facility Registry is populated with at least the facilities in the relevant district.

#### Input Fields

| Field | Type | Mandatory | Description |
|-------|------|-----------|-------------|
| Patient's Location (Mandal) | Dropdown (Mandal list, filtered by district) | Yes | Used to calculate distance to candidate facilities |
| Condition / Symptom Category | Searchable dropdown | Yes | Mapped to one or more specialties by the system |
| ICD-10 Code | Optional text search | No | Alternative to condition dropdown; both can be used |
| Urgency Level | Radio: Routine / Urgent / Emergency | Yes | Influences ranking and filters out facilities not equipped for emergency |

#### Recommendation Logic

```
Step 1 — Map Condition to Specialty
  Input: selected condition/symptom or ICD-10 code
  Output: one or more required Specialty IDs
  Source: Condition–Specialty Mapping table

Step 2 — Filter Facility Registry
  Include facilities where ALL of the following are true:
    a. Facility Tier > referring facility's tier
       (OR equal tier if required specialty not available at higher tier nearby)
    b. Facility has the required Specialty marked as Active
    c. Facility Is Active = true
    d. Facility has Available Beds > 0 (as per last manual update)
       Exception: if urgency = Emergency, show even at-capacity facilities
       but tag them as "High Load — confirm before sending"
    e. Facility data was updated within the last 12 hours
       Exception: show stale-data facilities with a warning label

Step 3 — Rank Filtered Facilities
  Primary sort: Distance from Patient's Mandal (ascending, using GPS coordinates)
  Secondary sort: Available Beds (descending)
  Return: Top 5 results

Step 4 — Expand Search If Needed
  If fewer than 3 results found within the patient's district:
    Expand search to neighbouring districts
    Label these results: "Outside your district — [District Name]"
```

#### Results Display

Each facility card in the results shows:

| Field | Description |
|-------|-------------|
| Facility Name | Full name |
| Tier Badge | SC / PHC / CHC / AH / DH / TH |
| Distance | Approximate km from patient's mandal |
| Available Specialties | List of currently active specialties |
| Available Beds | Number as last reported + timestamp of last update |
| Bed Data Age | Warning icon if data > 12 hours old |
| Address | Full address |
| Contact Number | Clickable on mobile (tel: link) |
| Action | "Select for Referral" button |

#### Stale Data Warning
If a facility's bed data has not been updated in more than 12 hours, the card displays:
> ⚠️ Bed data last updated [N] hours ago. Confirm availability before sending patient.

#### At-Capacity Warning (Emergency only)
If Available Beds = 0 and urgency = Emergency:
> ⚠️ This facility is currently reporting full capacity. Showing for emergency use — contact facility before sending patient.

---

### 5.3 Standalone Facility Lookup (Without Referral)

A user (typically an ANM) may use the Facility Finder purely to get information and advise the patient verbally, without creating a formal referral.

- After viewing results, user can close the Facility Finder without proceeding to referral.
- The lookup is **not logged** as a referral activity. It leaves no referral record.
- User can note the facility contact number and call directly.

---

### 5.4 Condition–Specialty Mapping Management

Managed by SADMIN through the Admin panel.

| Field | Type | Description |
|-------|------|-------------|
| Condition Label | Text | Human-readable symptom name (e.g., "High-risk pregnancy") |
| ICD-10 Range / Code | Text | Optional ICD-10 code or range (e.g., O00–O99) |
| Required Specialty | Multi-select from Specialty list | One or more specialties the condition maps to |
| Priority Order | Number | Controls display order when multiple conditions match |
| Is Active | Toggle | Inactive mappings are excluded from Facility Finder |

SADMIN can add, edit, activate, or deactivate mappings from the admin panel without requiring a code deployment.

---

## 6. Module 3 — Patient Registration

### 6.1 Patient Search / Registration Flow

```
1. Staff member (MO, ASHA, COUNTER) navigates to "Find or Register Patient"
2. System displays a search bar
3. Staff enters patient's mobile number (10 digits) or name
4. System searches existing patient records:
   a. Match found by mobile number → display patient record for confirmation
   b. Match found by name (may return multiple) → display list; staff selects correct record
   c. No match → prompt: "No patient found. Register as new?"
5. If registering new patient:
   - Staff completes the New Patient form (see fields below)
   - Staff saves → Patient ID assigned; record created
6. Patient record is now active for referral creation
```

### 6.2 Patient Registration Form

| Field | Type | Mandatory | Validation / Notes |
|-------|------|-----------|-------------------|
| Full Name | Text | Yes | Min 2 characters; max 100 |
| Date of Birth | Date picker | Yes | Must be in the past; age calculated automatically |
| Age (auto-calculated) | Read-only display | — | Derived from DOB |
| Sex | Dropdown: Male / Female / Other | Yes | — |
| Village | Text | Yes | Free text (village name) |
| Mandal | Dropdown | Yes | Filtered by District |
| District | Dropdown | Yes | Telangana districts list |
| Mobile Number | 10-digit numeric | Yes | Patient's own, or family member's, or ASHA worker's |
| Alternate Mobile | 10-digit numeric | No | Secondary contact |
| Aadhaar Number | 12-digit numeric | No | Stored masked (XXXX-XXXX-1234); never displayed in full |
| ABHA ID | Text | No | 14-digit health account number |

### 6.3 Patient Record — Data Rules

- **Duplicate prevention:** If a mobile number being registered already exists on another patient record, the system alerts the staff: *"This mobile number is already used for [Name], DOB [date]. Is this the same person?"* Staff can confirm (merge), create a new record (with a different mobile number), or cancel.
- **Aadhaar masking:** Aadhaar number is stored in encrypted form. The UI always shows only the last 4 digits: e.g., `XXXX-XXXX-4567`.
- **Editing:** Patient records can be edited by the creating staff member or any MO / SADMIN. All edits are logged.

### 6.4 Returning Patient

If a patient is found by search:
- Staff reviews the displayed record (name, DOB, sex, village, district).
- Staff confirms it is the correct person before proceeding.
- System shows previous referral history for this patient (count and dates only — not clinical details unless the viewing user is at the referring or receiving facility of those referrals).

---

## 7. Module 4 — Referral Creation and Management

### 7.1 Referral Creation Flow

```
Entry points:
  A. From Facility Finder → "Select for Referral" → referral form pre-populated
  B. From Patient Record → "Create New Referral" → staff selects facility manually

Step 1: Select or Confirm Patient
  - If entering via A: patient must already be selected/registered
  - If entering via B: patient is already selected (entry from patient record)

Step 2: Complete Referral Form (see fields below)

Step 3: Review and Submit
  - Staff reviews a summary screen before final submission
  - Clicks "Submit Referral"

Step 4: Referral ID Generated
  - System generates Referral ID: TS-[FAC_CODE]-[YYYY]-[SEQUENCE]
    Example: TS-PHC-NLG-2026-00012345
  - Sequence is a zero-padded 8-digit auto-increment per facility per year
  - If offline: Referral ID is generated client-side using a UUID-based format;
    reconciled with server sequence on sync

Step 5: Post-Submission Actions (on confirmation screen)
  - "Send SMS to Patient" button (see Module 5)
  - "Print Referral Summary" button (generates PDF)
  - "Request 108 Ambulance" button (visible only if urgency = Emergency)
  - "Back to Dashboard" link
```

---

### 7.2 Referral Form Fields

#### Section A — Clinical Details

| Field | Type | Mandatory | Notes |
|-------|------|-----------|-------|
| Chief Complaint | Text area | Yes | Max 500 characters; what the patient presents with |
| Duration of Complaint | Text (e.g., "3 days", "2 weeks") | Yes | Free text |
| Examination Findings | Text area | No | Physical exam findings; max 1000 characters |
| Provisional Diagnosis | Searchable dropdown (ICD-10 or condition label) + free text | Yes | Staff can type a condition name or ICD-10 code; or select from dropdown |
| Reason for Referral | Dropdown with text expansion | Yes | Options: Beyond facility capability / Specialist required / Diagnostic equipment required / Bed not available at current facility / Patient / family request / Other (free text) |
| Urgency Level | Radio buttons | Yes | Routine / Urgent / Emergency |

#### Section B — Receiving Facility

| Field | Type | Mandatory | Notes |
|-------|------|-----------|-------|
| Receiving Facility | Pre-filled from Facility Finder OR searchable dropdown | Yes | Shows facility name, tier, and district |
| Required Specialty | Auto-filled from Facility Finder OR dropdown | Yes | Specialty the patient needs at receiving facility |
| Override Reason | Text area | Conditional | Mandatory if staff selects a facility NOT in the top 3 recommendations |

#### Section C — Attachments

| Field | Type | Mandatory | Notes |
|-------|------|-----------|-------|
| Supporting Documents | File upload | No | Accept: JPG, PNG, PDF. Max 10 MB per file. Max 5 files per referral. |

---

### 7.3 Referral ID Format

```
Format: TS-[FAC_CODE]-[YYYY]-[SEQUENCE]

Where:
  TS       = State code (Telangana)
  FAC_CODE = Short code for referring facility (e.g., PHC-NLG for PHC Nalgonda,
             CHC-VKB for CHC Vikarabad)
  YYYY     = 4-digit year of creation
  SEQUENCE = 8-digit zero-padded sequential number, resets each year per facility

Example: TS-PHC-NLG-2026-00012345
```

---

### 7.4 Referral Status Lifecycle

```
CREATED
  │
  ├─► (Receiving facility views the referral)
  │
ACKNOWLEDGED
  │
  ├─► Accept ──────────────────────────────► ACCEPTED
  │                                              │
  ├─► Defer (reason + alternate suggested) ──► DEFERRED
  │                                              │
  └─► Redirect (to another facility) ─────────► REDIRECTED
                                                 │
                                      (New referral created
                                       at receiving facility
                                       to the redirected facility)

ACCEPTED
  │
  ├─► Patient travels to facility
  │
PATIENT ARRIVED (marked by counter/nursing staff)
  │
  ├─► Specialist sees patient; records outcome
  │
OUTCOME RECORDED (terminal state)

Additional terminal states:
  CANCELLED — referring staff cancels before the patient arrives
              (with mandatory reason; only allowed before PATIENT ARRIVED)
  EXPIRED   — Routine referral not acted upon within 7 days
              (system auto-transitions; alert sent to referring staff)
```

---

### 7.5 Referral Detail View (Referring Staff)

Referring staff can view any referral they created. The detail view shows:

- Referral ID, date/time created
- Patient name and age/sex (masked mobile number)
- Receiving facility name, address, contact
- Urgency level
- Clinical details (chief complaint, diagnosis, reason)
- Current status with timestamps for each status change
- SMS send log (whether patient SMS was triggered, when, to which number)
- Ambulance status (if requested)
- Outcome (visible once recorded by receiving facility)
- Attached documents (viewable)
- Print / re-print referral summary PDF

---

### 7.6 Printable Referral Summary (PDF)

The PDF is formatted for A5 or A4 printing and contains:

```
┌─────────────────────────────────────────────┐
│  GOVERNMENT OF TELANGANA                    │
│  Digital Hospital Referral System           │
├─────────────────────────────────────────────┤
│  REFERRAL ID: TS-PHC-NLG-2026-00012345      │
│  Date: 29-Jun-2026   Time: 10:34 AM         │
├─────────────────────────────────────────────┤
│  PATIENT                                    │
│  Name: Ramaiah G   Age: 45   Sex: Male      │
│  Village: Miryalaguda, Nalgonda Dist.       │
├─────────────────────────────────────────────┤
│  REFERRED FROM                              │
│  PHC Miryalaguda, Nalgonda                  │
│  Dr. Ramesh Kumar (MO)                      │
├─────────────────────────────────────────────┤
│  REFERRED TO                                │
│  District Hospital Nalgonda                 │
│  Dept: Orthopaedics                         │
│  Address: Nalgonda Town, Nalgonda Dist.     │
│  Contact: 08682-XXXXXX                      │
├─────────────────────────────────────────────┤
│  CLINICAL DETAILS                           │
│  Complaint: Fracture — right leg, 2 days    │
│  Diagnosis: S82.1 — Fracture of tibia       │
│  Urgency: URGENT                            │
│  Reason: Orthopaedic specialist required    │
├─────────────────────────────────────────────┤
│  Please present this slip at the OPD        │
│  counter and quote your Referral ID.        │
│                                             │
│  [QR CODE — encodes Referral ID]            │
└─────────────────────────────────────────────┘
```

> The PDF includes a QR code encoding the Referral ID. Counter staff at receiving facilities can scan this to retrieve the referral record instantly.

---

## 8. Module 5 — Staff-Triggered Patient SMS

### 8.1 Purpose

After a referral is created, the healthcare worker may send an SMS to the patient or their family member. This is **explicitly triggered by the staff member** — it is never sent automatically.

### 8.2 SMS Trigger Flow

```
1. Referral confirmed screen is displayed with "Send SMS to Patient" button
2. Staff clicks the button
3. System displays a pre-send review panel:
   a. Recipient mobile number (pre-filled from patient record; editable)
   b. Preview of the SMS content in Telugu and English
   c. Option to send to an alternate number (e.g., ASHA worker's phone)
4. Staff confirms the number and clicks "Send SMS"
5. System dispatches the SMS via the SMS gateway
6. System displays:
   ✓ SMS Sent — "[masked number]" — [timestamp]
   OR
   ✗ SMS Failed — [reason if available] — with options: Retry / Mark as Verbally Communicated
7. Send event logged against the referral record
```

### 8.3 SMS Content Template

The SMS is a single message in both Telugu and English.

**Telugu portion (first):**
```
ప్రియమైన [పేరు],
మీకు రెఫెరల్ ఇవ్వబడింది.
రెఫెరల్ ID: TS-PHC-NLG-2026-00012345
ఆసుపత్రి: జిల్లా ఆసుపత్రి నల్గొండ
విభాగం: ఆర్థోపెడిక్స్
చిరునామా: నల్గొండ టౌన్, నల్గొండ జిల్లా
సంప్రదించండి: 08682-XXXXXX
వేగిరం వెళ్ళండి.
```

**English portion (second):**
```
Dear [Name],
You have been referred for medical care.
Referral ID: TS-PHC-NLG-2026-00012345
Hospital: District Hospital Nalgonda
Dept: Orthopaedics
Address: Nalgonda Town, Nalgonda District
Contact: 08682-XXXXXX
Urgency: URGENT. Please go as soon as possible.
Govt of Telangana - DHRS
```

### 8.4 SMS Rules

| Rule | Detail |
|------|--------|
| Trigger | Manual only — staff must explicitly click "Send SMS" |
| Timing | Can be triggered at any time after referral creation, not just immediately |
| Re-send | Staff can trigger the SMS again (e.g., if patient missed the first one); each send is logged separately |
| Recipient options | Patient mobile / Family mobile / ASHA worker mobile (any valid 10-digit number) |
| Failure handling | System retries once after 30 seconds; if still failed, alerts staff and offers "Mark as Verbally Communicated" to log that the patient was informed without SMS |
| Language | Always bilingual — Telugu first, English second, in the same message |
| Character limit | SMS may span 2 concatenated messages if over 160 characters — the gateway handles concatenation |

---

## 9. Module 6 — Receiving Facility Workflow

### 9.1 Incoming Referrals Dashboard

Accessible by: SPEC, COUNTER, SUPT

**Dashboard Layout:**

```
┌─────────────────────────────────────────────────────────────┐
│  Incoming Referrals — District Hospital Nalgonda            │
│  [Filter: All / Pending / Accepted / Arrived / Completed]   │
│  [Date range picker]  [Search by Referral ID / Patient Name]│
├─────────────────────────────────────────────────────────────┤
│ ⚡ EMERGENCY (2)                                             │
│  TS-PHC-NLG-2026-00012345 | Ramaiah G | Orthopaedics        │
│  Referred by: PHC Miryalaguda | 10:34 AM | PENDING          │
│  [View] [Accept] [Redirect]                                  │
├─────────────────────────────────────────────────────────────┤
│ ⚠ URGENT (5)                                                │
│  [list of urgent referrals]                                  │
├─────────────────────────────────────────────────────────────┤
│ • ROUTINE (12)                                               │
│  [list of routine referrals]                                 │
└─────────────────────────────────────────────────────────────┘
```

- List is sorted: Emergency first → Urgent → Routine; within each group, newest first.
- Auto-refreshes every 2 minutes.
- Red badge on browser tab if there are unacknowledged Emergency referrals.

---

### 9.2 Referral Actions by Receiving Facility

#### Accept

```
1. SPEC or SUPT clicks "Accept"
2. Optional: enter an appointment slot or expected ward (text field)
3. Confirms → Referral status → ACCEPTED
4. System sends in-app notification to referring staff member: "Your referral [ID] has been accepted by [Facility]."
```

#### Defer

```
1. SPEC or SUPT clicks "Defer"
2. Mandatory fields:
   a. Reason for deferral (dropdown: Specialist unavailable / No beds / Patient already known to another facility / Other)
   b. Free text explanation (mandatory if "Other")
   c. Suggested alternate facility (searchable from facility registry; optional but strongly prompted)
3. Confirms → Referral status → DEFERRED
4. System notifies referring staff: "Referral [ID] was deferred by [Facility]. Reason: [reason]. Suggested alternate: [facility]."
5. Referring staff receives notification and must take next action (send patient to alternate, or create new referral)
```

#### Redirect

```
1. SUPT or SPEC clicks "Redirect"
2. Mandatory fields:
   a. New receiving facility (searchable dropdown — must be different from current)
   b. Reason for redirect
3. Confirms → Original referral status → REDIRECTED
4. System creates a new referral record (copy of clinical details) addressed to the new facility
5. New referral ID generated; both referring staff and new receiving facility are notified
6. Patient SMS can be re-triggered by referring staff with updated facility details
```

---

### 9.3 Patient Arrival — Mark Arrived

Who: COUNTER or SPEC or SUPT

```
1. Staff navigates to "Mark Patient Arrival"
2. Two methods:
   a. Scan QR code from printed referral summary → referral loaded instantly
   b. Type Referral ID manually → referral retrieved
3. Staff confirms: "Is this patient [Name], referred by [Facility] for [Specialty]?"
4. Clicks "Confirm Arrival" → status → PATIENT ARRIVED; timestamp recorded
5. System sends in-app notification to referring staff: "Patient [Name] has arrived at [Facility] for referral [ID]."
6. OPD registration panel opens pre-populated with patient data for counter staff to register the patient in the local OPD system
```

---

### 9.4 Referral Outcome Recording

Who: SPEC (treating specialist)

```
1. SPEC opens the referral from their Incoming Referrals list (status = PATIENT ARRIVED)
2. Clicks "Record Outcome"
3. Fills in:
   a. Confirmed Diagnosis (ICD-10 searchable + free text)
   b. Treatment Summary (text area; max 2000 characters)
   c. Outcome Type (dropdown):
      - Treated and Discharged
      - Admitted (inpatient)
      - Referred Further (to a higher-tier facility)
      - Deceased
   d. Discharge Date (date picker; mandatory if "Treated and Discharged" or "Admitted")
4. Submits → Referral status → OUTCOME RECORDED (terminal)
5. Referring staff can now see the outcome in their referral detail view
```

---

## 10. Module 7 — Facility Registry and Capacity Management

### 10.1 Facility Registry Data

The Facility Registry is the master list of all government health facilities. It is the data source for the Facility Finder recommendation engine.

#### Facility Record Fields

| Field | Type | Mandatory | Notes |
|-------|------|-----------|-------|
| Facility ID | Auto-generated | System | Unique identifier |
| Facility Name | Text | Yes | Official government name |
| Short Code (FAC_CODE) | Text (uppercase, hyphenated) | Yes | Used in Referral ID; e.g., PHC-NLG |
| Tier | Dropdown: SC / PHC / CHC / AH / DH / TH | Yes | — |
| District | Dropdown | Yes | One of 33 Telangana districts |
| Mandal | Dropdown | Yes | Filtered by district |
| Address | Text area | Yes | Full postal address |
| GPS Latitude | Decimal | Yes | Used for distance calculation |
| GPS Longitude | Decimal | Yes | Used for distance calculation |
| Contact Number | 10-digit or STD+number | Yes | General OPD line |
| Emergency Contact Number | 10-digit or STD+number | No | Used for auto-call on Emergency referrals |
| Total Bed Count | Integer | Yes | Sanctioned beds |
| Is Active | Boolean | Yes | Inactive facilities excluded from Finder |
| Created By | User ID | System | Auto-populated |
| Created At | Timestamp | System | Auto-populated |

---

### 10.2 Daily Bed and Service Status Update (Facility Data Administrator)

#### Who: FDA, SUPT

```
1. FDA logs in and navigates to "Update Facility Status"
2. Current status panel shows:
   a. Last update timestamp
   b. Total Beds
   c. Currently Occupied (editable)
   d. Available Beds (auto-calculated: Total − Occupied)
   e. Specialty list with toggle (Active / Unavailable) for each
3. FDA updates occupied bed count
4. For any specialty marked Unavailable:
   a. Reason (text): e.g., "Dr. Sharma on leave"
   b. Expected restoration date (date picker)
5. Saves → timestamp recorded; Facility Finder immediately reflects updated data
```

#### Stale Data Alert Logic

| Time Since Last Update | System Behaviour |
|------------------------|-----------------|
| < 12 hours | Facility shown normally in Finder |
| 12–24 hours | Yellow warning label on facility card in Finder; note to referrer to confirm |
| > 24 hours | Orange warning label; DHO receives a summary of non-updated facilities in their district |
| > 48 hours | Red warning; facility card still shown but prominently flagged |

---

### 10.3 Bulk Data Import (One-Time and Periodic)

#### Who: FDA, SADMIN

The import facility allows loading facility master data from a structured Excel or CSV file. This is primarily used at onboarding but can also be used for periodic bulk updates.

#### Import Flow

```
1. User navigates to Facility Management → Import Data
2. Downloads the system-provided Excel template (pre-formatted with column headers)
3. Fills in facility data in the template
4. Uploads the file (accepts .xlsx, .xls, .csv; max file size 10 MB)
5. System parses and validates each row:
   a. Checks all mandatory columns are populated
   b. Validates Tier value against allowed values (SC / PHC / CHC / AH / DH / TH)
   c. Validates District against the 33 Telangana districts list
   d. Validates GPS coordinates are valid decimal numbers
   e. Checks for duplicate Facility Name + District combinations
6. Validation summary displayed:
   - Total rows: N
   - Valid rows ready to import: N
   - Rows with errors: N (listed with row number and error detail)
7. User can:
   a. Proceed with valid rows only (errors skipped)
   b. Download error report, fix the source file, and re-upload
8. User confirms import → valid rows committed to facility registry
9. Import log entry created (file name, row counts, imported by, imported at)
```

#### Excel Template Column Structure

| Column | Required | Allowed Values / Format |
|--------|----------|------------------------|
| Facility Name | Yes | Text |
| Short Code | Yes | Uppercase letters and hyphens; unique |
| Tier | Yes | SC / PHC / CHC / AH / DH / TH |
| District | Yes | Must match Telangana district list |
| Mandal | Yes | Must match Mandal list for the given District |
| Address | Yes | Free text |
| GPS Latitude | Yes | Decimal (e.g., 17.3850) |
| GPS Longitude | Yes | Decimal (e.g., 78.4867) |
| Contact Number | Yes | 10-digit or STD+number |
| Emergency Contact | No | 10-digit or STD+number |
| Total Beds | Yes | Positive integer |
| Specialties | No | Comma-separated specialty names (must match system specialty list) |

---

### 10.4 Specialty Management

SADMIN manages the master list of specialties available in the system.

| Operation | Who | Behaviour |
|-----------|-----|-----------|
| Add specialty | SADMIN | Creates a new Specialty entry; becomes available for facility-specialty linking |
| Edit specialty name | SADMIN | Updates name; reflected in all linked facilities |
| Deactivate specialty | SADMIN | Specialty no longer appears in Finder; existing referrals referencing it are unaffected |
| Link specialty to facility | SADMIN, FDA | Adds a Facility-Specialty record; default status = Active |
| Mark specialty unavailable at facility | FDA, SUPT | Sets Is Active = false with reason and expected restoration date |

---

## 11. Module 8 — Ambulance Coordination (108 Integration)

### 11.1 Ambulance Request Flow

Available only for referrals with Urgency = **Emergency**.

```
1. After referral submission (status = CREATED), confirmation screen shows "Request 108 Ambulance" button
2. Staff clicks the button
3. System displays a pre-dispatch confirmation panel:
   - Pickup location: [Current facility address — editable if different]
   - Destination: [Receiving facility address]
   - Patient name: [From referral]
   - Referral ID: [Generated ID]
4. Staff confirms → System calls the GVK EMRI 108 API with the above details
5. Response handling:
   SUCCESS: Status updated to "Requested"; ambulance tracking panel appears on referral detail
   FAILURE: Error message shown; 108 helpline number displayed prominently for manual dispatch
6. Dispatch status (Requested → Dispatched → En Route → Arrived) updates in the referral detail view as callbacks are received from the 108 API
```

### 11.2 API Failure Fallback

If the 108 API is unavailable or returns an error:
- System displays: *"Ambulance request could not be sent automatically. Please call 108 immediately."*
- A large clickable "Call 108" button is displayed (tel: 108).
- Staff can manually mark "Ambulance arranged manually" on the referral to log the action.

---

## 12. Module 9 — Teleconsultation Integration (eSanjeevani)

### 12.1 Teleconsult Before Referral Flow

```
1. MO opens a patient record or is on the Facility Finder screen
2. A prompt is shown: "Not sure if referral is needed? Consult a specialist via eSanjeevani first."
3. MO selects "Start Teleconsult"
4. System opens eSanjeevani session in a new browser tab (deep link with patient context pre-filled if eSanjeevani API supports it)
5. MO conducts the teleconsultation with an available specialist

Outcome A — Case resolved remotely:
  6a. MO returns to DHRS, clicks "Teleconsult Done — No Referral Needed"
  7a. MO enters teleconsult summary notes (text area)
  8a. Encounter is logged in DHRS as a Teleconsult Encounter (not a Referral)
  9a. No Referral ID is generated

Outcome B — Physical referral required:
  6b. MO returns to DHRS, clicks "Convert to Referral"
  7b. Referral form opens; teleconsult notes are pre-filled in the "Examination Findings" field
  8b. MO completes the referral form and proceeds with standard Workflow 2
```

### 12.2 Teleconsult Encounter Record

When a teleconsult results in no referral (Outcome A), a Teleconsult Encounter record is created:

| Field | Description |
|-------|-------------|
| Encounter ID | Auto-generated |
| Patient ID | Linked patient |
| Conducted By | Referring MO |
| Specialist (if known) | From eSanjeevani response |
| Date / Time | Timestamp |
| Summary Notes | MO-entered summary |
| Outcome | No referral needed |

These encounters are visible in the MO's activity history and in state analytics (to measure teleconsult usage vs. referral avoidance).

---

## 13. Module 10 — Notifications and Alerts

### 13.1 Notification Events Summary

| Event | Recipients | Channel | Trigger |
|-------|-----------|---------|---------|
| Referral submitted | Receiving facility designated contact | Dashboard notification + SMS | Automatic on submission |
| Emergency referral submitted | Receiving facility emergency contact | Dashboard + SMS + Voice call | Automatic on submission with urgency = Emergency |
| Referral accepted | Referring staff member | In-app notification | When SPEC / SUPT accepts |
| Referral deferred | Referring staff member | In-app notification + SMS | When SPEC / SUPT defers |
| Referral redirected | Referring staff member + new receiving facility | In-app notification + SMS | When referral is redirected |
| Patient arrived | Referring staff member | In-app notification | When counter / SPEC marks arrival |
| Outcome recorded | Referring staff member | In-app notification | When SPEC records outcome |
| Referral unacknowledged (Routine/Urgent > 1 hr) | DHO | SMS | Auto-triggered by system timer |
| Referral unacknowledged (Emergency > 15 min) | DHO | SMS | Auto-triggered by system timer |
| Bed data not updated > 24 hrs | DHO | SMS summary (daily digest) | Auto-triggered daily at 8 AM |
| New user registered | New user | Welcome SMS | On account creation by admin |
| Patient SMS triggered | Logged against referral (no new notification) | — | Manual by staff |

### 13.2 In-App Notification Centre

All users have a notification bell icon in the top navigation. It shows:
- Unread notification count as a badge
- A dropdown list of the last 20 notifications
- Each notification links to the relevant referral or record
- Notifications older than 30 days are auto-archived

### 13.3 SMS Notification Content Standards

All SMS messages sent by the system (not patient SMS) use pre-approved DLT-registered templates in English. These are short (< 160 characters where possible) and follow the format:

```
DHRS-TS: [message body] - Ref ID [TS-XXXX] - Reply HELP to [sender ID] for assistance.
```

---

## 14. Module 11 — Analytics and Reporting

### 14.1 Dashboard — Medical Officer / ANM (Personal View)

Accessible by: MO, ASHA

| Widget | Description |
|--------|-------------|
| My Referrals — Summary | Total created this month; count by status (Pending / Accepted / Arrived / Completed) |
| Recent Referrals | Table: last 10 referrals with Referral ID, patient name, facility, status, date |
| Pending Action | Referrals that are DEFERRED and need the MO to take next step |
| Outcome Feed | Last 5 referrals where outcome has been recorded by the receiving facility |

---

### 14.2 Dashboard — District Health Officer (DHO View)

Accessible by: DHO

| Widget / Report | Description |
|-----------------|-------------|
| Total Referrals This Month | By facility in the district |
| Referral Volume Trend | Line chart: daily referrals over the last 30 days |
| By Urgency Distribution | Pie chart: Routine / Urgent / Emergency split |
| By Condition Category | Bar chart: top 10 conditions driving referrals this month |
| By Specialty | Heatmap: which specialties are most referred to |
| Acceptance Rate by Receiving Facility | Table: % Accepted / Deferred / Redirected per facility |
| Average Time to Acknowledgement | By facility |
| Facilities with Stale Bed Data | List of facilities not updated in > 12 hours |
| Escalation Log | Referrals that triggered DHO escalation alert this month |
| Date Range Filter | Apply to all widgets |
| Export | PDF / Excel |

---

### 14.3 Dashboard — State Admin (State View)

Accessible by: SADMIN

All DHO-level metrics available, plus:

| Widget / Report | Description |
|-----------------|-------------|
| State-Wide Referral Volume | By district, by tier, by month |
| Inter-Tier Flow | Sankey diagram: referral flows between facility tiers |
| Wrong-Referral Rate | % of referrals deferred by receiving facility per district |
| Outcome Distribution | State-wide % Discharged / Admitted / Referred Further / Deceased |
| Teleconsult vs Referral | Count of teleconsult encounters vs. referrals created |
| Facility Load Ranking | Facilities ranked by incoming referral volume vs. reported capacity |
| District Comparison | Side-by-side metrics across all 33 districts |
| Export | PDF / Excel |

---

### 14.4 Report Filters (All Dashboards)

| Filter | Options |
|--------|---------|
| Date Range | Preset: Today / This Week / This Month / Last 3 Months / Custom range |
| District | All / specific district (SADMIN only) |
| Facility | All / specific facility |
| Urgency Level | All / Routine / Urgent / Emergency |
| Condition Category | All / specific category |
| Status | All / specific status |

---

## 15. Module 12 — System Administration

### 15.1 Admin Panel Sections

Accessible by: SADMIN (full access); DHO (user management for own district only)

| Section | Functions |
|---------|-----------|
| User Management | Create, edit, deactivate, reactivate users; filter by role, facility, district, status |
| Facility Registry | Add / edit / deactivate facilities; view import history |
| Data Import | Upload Excel/CSV; view import log |
| Specialty Management | Add / edit / deactivate specialties in the master list |
| Condition–Specialty Mapping | Add / edit / deactivate condition-to-specialty mappings |
| SMS Templates | View registered DLT templates (read-only for audit purposes) |
| Audit Log | View all system actions by user, date range, and action type |
| System Configuration | OTP expiry duration; stale data threshold; escalation timers (editable by SADMIN only) |

### 15.2 Audit Log

Every user action is logged. The audit log is viewable by SADMIN and is not editable or deletable.

| Log Field | Description |
|-----------|-------------|
| Log ID | Auto-generated sequence |
| Timestamp | Date and time (IST) |
| User ID | Who performed the action |
| User Role | Role at time of action |
| Facility | Facility of the user |
| Action Type | LOGIN / LOGOUT / CREATE_REFERRAL / UPDATE_BED / SEND_SMS / IMPORT / etc. |
| Entity Type | What was acted on (Referral / Patient / Facility / User / etc.) |
| Entity ID | ID of the affected record |
| IP Address | Client IP (masked last octet for privacy) |
| Details | Summary of what changed |

---

## 16. Cross-Cutting Concerns

### 16.1 Offline / Low-Connectivity Support

| Behaviour | Detail |
|-----------|--------|
| Referral form offline composability | The referral form (Sections A and B) can be filled in without a network connection using browser local storage |
| Offline Referral ID | A temporary UUID-based ID is generated client-side: `TEMP-[UUID]`. On sync, the server assigns the final formatted ID and the temporary ID is updated in the browser |
| Auto-sync | When the browser detects network availability, any queued referrals are automatically submitted |
| Sync status indicator | A persistent banner shows: "You are offline — referrals will be submitted when connectivity is restored" |
| Facility Finder offline | Not available offline (requires live data). Displays: "Facility search requires internet connection. You can still complete the referral form and submit when connected." |
| SMS and notifications | Cannot be sent offline; queued and dispatched on reconnection |

### 16.2 Language Support

| Element | Behaviour |
|---------|-----------|
| UI language toggle | Globe icon in top navigation; toggles all labels, menus, and prompts between Telugu (తెలుగు) and English |
| Default language | Determined by browser language preference on first visit; user preference persisted per browser session |
| Patient SMS | Always bilingual — Telugu first, English second, in the same SMS message |
| Referral PDF | Bilingual — both Telugu and English sections printed side by side |
| Error messages | Shown in selected UI language |
| ICD-10 and condition labels | Displayed in English with Telugu translations where available |

### 16.3 Data Privacy and Security

| Control | Implementation |
|---------|---------------|
| Data in transit | All HTTP traffic over TLS 1.2+ (HTTPS only; HTTP redirected) |
| Data at rest | Database encrypted using AES-256 |
| Aadhaar handling | Stored encrypted; only last 4 digits displayed in UI |
| Mobile numbers | Patient mobile numbers masked in display (e.g., 98XXXXX123) except when triggering SMS |
| PII in URLs | No patient ID, mobile number, or Aadhaar in URL query strings |
| PII in server logs | Server logs scrubbed of mobile numbers and Aadhaar values |
| OTP brute force | Account locked for 1 hour after 5 consecutive failed OTP attempts |
| Session fixation | New session token issued on every login |
| Role enforcement | All data queries server-side filtered by the authenticated user's facility and role — no client-side-only access control |

### 16.4 Accessibility

| Standard | Requirement |
|----------|-------------|
| GIGW v2.0 | All pages must comply |
| Touch targets | Minimum 44 × 44 px for all interactive elements |
| Font size | Minimum 16px body text; user can increase via browser zoom without layout breaking |
| Colour contrast | Minimum 4.5:1 ratio for normal text (WCAG AA) |
| High contrast mode | Accessible via a toggle in the user settings panel |
| Keyboard navigation | All interactive elements reachable via Tab key; focus indicators visible |
| Screen width | Fully functional at 360 px minimum width (smallest common Android screen) |
| Forms | All form fields have visible labels (no placeholder-only labelling) |

---

## 17. Screen Inventory

| Screen ID | Screen Name | Accessible By |
|-----------|-------------|---------------|
| SCR-01 | Login — Mobile Number Entry | All (unauthenticated) |
| SCR-02 | Login — OTP Verification | All (unauthenticated) |
| SCR-03 | Home Dashboard | Role-specific variant for each role |
| SCR-04 | Facility Finder | ASHA, MO, SADMIN |
| SCR-05 | Facility Finder Results | ASHA, MO, SADMIN |
| SCR-06 | Facility Detail View (from Finder) | ASHA, MO, SADMIN |
| SCR-07 | Patient Search | MO, ASHA, COUNTER, SADMIN |
| SCR-08 | New Patient Registration Form | MO, ASHA, COUNTER, SADMIN |
| SCR-09 | Patient Record View | MO, ASHA, COUNTER, SPEC, SADMIN |
| SCR-10 | Create Referral Form | MO, ASHA, SADMIN |
| SCR-11 | Referral Review and Submit | MO, ASHA, SADMIN |
| SCR-12 | Referral Confirmation (post-submit) | MO, ASHA, SADMIN |
| SCR-13 | Send SMS to Patient (panel on SCR-12) | MO, ASHA, SADMIN |
| SCR-14 | Referral Detail View (referring side) | MO, ASHA, SADMIN |
| SCR-15 | My Referrals List | MO, ASHA |
| SCR-16 | Incoming Referrals Dashboard | SPEC, COUNTER, SUPT, SADMIN |
| SCR-17 | Incoming Referral Detail (receiving side) | SPEC, SUPT, SADMIN |
| SCR-18 | Mark Patient Arrived | SPEC, COUNTER, SUPT |
| SCR-19 | Record Referral Outcome | SPEC, SUPT |
| SCR-20 | Referral Lookup by ID (counter) | COUNTER, SPEC, SUPT |
| SCR-21 | Update Facility Status (bed + specialty) | FDA, SUPT |
| SCR-22 | Import Facility Data | FDA, SADMIN |
| SCR-23 | Import Validation Results | FDA, SADMIN |
| SCR-24 | Teleconsult Entry Point | MO |
| SCR-25 | Teleconsult Outcome Entry | MO |
| SCR-26 | Analytics Dashboard (MO/ASHA view) | MO, ASHA |
| SCR-27 | Analytics Dashboard (DHO view) | DHO |
| SCR-28 | Analytics Dashboard (State view) | SADMIN |
| SCR-29 | User Management — List | DHO, SADMIN |
| SCR-30 | User Management — Add/Edit | DHO, SADMIN |
| SCR-31 | Facility Registry — List | SADMIN |
| SCR-32 | Facility Registry — Add/Edit | SADMIN |
| SCR-33 | Specialty Management | SADMIN |
| SCR-34 | Condition–Specialty Mapping | SADMIN |
| SCR-35 | Audit Log Viewer | SADMIN |
| SCR-36 | Notification Centre | All authenticated users |
| SCR-37 | User Profile / Settings (language, password) | All authenticated users |

---

## 18. Use Case Summary

| UC ID | Use Case | Primary Actor | Trigger |
|-------|----------|---------------|---------|
| UC-01 | Log in to the system | Any healthcare staff | Opening the application |
| UC-02 | Find an appropriate facility for a patient's condition | MO / ANM | Patient presents with a condition beyond current facility capability |
| UC-03 | Register a new patient | MO / ANM / Counter | Patient not found in system |
| UC-04 | Create a referral | MO / ANM | Decision made to refer patient to another facility |
| UC-05 | Trigger patient SMS | MO / ANM | After referral is created |
| UC-06 | Print referral summary PDF | MO / ANM | After referral is created, for patient to carry |
| UC-07 | Request 108 ambulance | MO / ANM | Emergency referral created |
| UC-08 | Initiate teleconsultation | MO | Before creating a referral, to seek specialist advice |
| UC-09 | Convert teleconsult to referral | MO | Specialist advises physical referral needed |
| UC-10 | View incoming referrals | SPEC / SUPT / Counter | Shift start or as referrals arrive |
| UC-11 | Accept a referral | SPEC / SUPT | Referral reviewed and accepted |
| UC-12 | Defer a referral | SPEC / SUPT | Facility cannot accept the referral |
| UC-13 | Redirect a referral | SPEC / SUPT | Patient should go to a different facility |
| UC-14 | Mark patient arrived | Counter / SPEC / SUPT | Patient presents at OPD with Referral ID |
| UC-15 | Look up patient by Referral ID | Counter | Patient at OPD counter |
| UC-16 | Record treatment outcome | SPEC | Treatment completed |
| UC-17 | Update bed availability | FDA / SUPT | Twice daily or when bed status changes |
| UC-18 | Mark specialty unavailable | FDA / SUPT | Specialist absent or equipment down |
| UC-19 | Import facility data from Excel | FDA / SADMIN | Onboarding or periodic bulk update |
| UC-20 | View personal referral history and outcomes | MO / ANM | Monitoring own referral performance |
| UC-21 | View district analytics dashboard | DHO | Routine monitoring or reporting |
| UC-22 | View state analytics dashboard | SADMIN | Oversight and planning |
| UC-23 | Create a new user account | SADMIN / DHO | New staff member onboarding |
| UC-24 | Deactivate a user account | SADMIN / DHO | Staff member leaves or changes facility |
| UC-25 | Manage condition–specialty mapping | SADMIN | New condition added or mapping needs correction |

---

## 19. Traceability Matrix (FRD to BRD)

| BRD Requirement | FRD Module / Section |
|-----------------|---------------------|
| BR-01: Facility Recommendation | Module 2 — Facility Finder (Section 5) |
| BR-02: Digital Referral Creation | Module 4 — Referral Creation (Section 7) |
| BR-03: Staff-Triggered SMS | Module 5 — Patient SMS (Section 8) |
| BR-04: Advance Notification to Receiving Facility | Module 10 — Notifications (Section 13.1) |
| BR-05: Facility and Capability Registry | Module 7 — Facility Registry (Section 10.1) |
| BR-06: Facility Data — Manual Entry and Migration | Module 7 — Sections 10.2, 10.3 |
| BR-07: Authentication (Mobile + OTP) | Module 1 — Section 4.1 |
| BR-08: Role-Based Access Control | Section 3 — Permissions Matrix |
| BR-09: Referral Tracking and Outcome Capture | Module 4 — Section 7.4; Module 6 — Section 9.4 |
| BR-10: Reporting and Analytics | Module 11 — Analytics (Section 14) |
| BR-11: Low-Connectivity Resilience | Cross-Cutting Concerns — Section 16.1 |
| FR-AUTH-01 to FR-AUTH-06 | Module 1 — Sections 4.1, 4.2 |
| FR-FIND-01 to FR-FIND-07 | Module 2 — Section 5.2 |
| FR-PAT-01 to FR-PAT-05 | Module 3 — Section 6 |
| FR-REF-01 to FR-REF-06 | Module 4 — Section 7 |
| FR-SMS-01 to FR-SMS-06 | Module 5 — Section 8 |
| FR-RCV-NOT-01 to FR-RCV-NOT-03 | Module 10 — Section 13.1 |
| FR-RCV-01 to FR-RCV-05 | Module 6 — Section 9 |
| FR-FAC-01 to FR-FAC-08 | Module 7 — Section 10 |
| FR-AMB-01 to FR-AMB-04 | Module 8 — Section 11 |
| FR-ESJ-01 to FR-ESJ-04 | Module 9 — Section 12 |
| FR-RPT-01 to FR-RPT-06 | Module 11 — Section 14 |

---

*End of Document*

---

*This FRD is a draft for review by the Department of Health, Medical and Family Welfare, Government of Telangana, and by the technical implementation team. Requirements marked "Phase 2" in the BRD are not covered in this document.*
