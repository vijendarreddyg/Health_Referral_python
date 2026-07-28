# System Requirements Specification (SRS)
## Digital Hospital Referral System (DHRS)
### Telangana State Government Health Facilities

---

**Document Version:** 1.0
**Date:** June 29, 2026
**Status:** Draft for Review
**Standard:** IEEE 830 / ISO/IEC 29148 aligned
**Parent Documents:**
- BRD v1.2 — Digital Hospital Referral System
- FRD v1.0 — Digital Hospital Referral System

**Prepared For:** Department of Health, Medical and Family Welfare, Telangana
**Prepared By:** Solution Architecture Team

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-06-29 | Draft | Initial SRS derived from FRD v1.0 and BRD v1.2 |

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Overall System Description](#2-overall-system-description)
3. [System Architecture Overview](#3-system-architecture-overview)
4. [Functional System Requirements](#4-functional-system-requirements)
   - 4.1 Authentication and Session Management
   - 4.2 User Account Management
   - 4.3 Facility Finder Engine
   - 4.4 Patient Registration and Records
   - 4.5 Referral Creation and Lifecycle Management
   - 4.6 Staff-Triggered Patient SMS
   - 4.7 Receiving Facility Workflow
   - 4.8 Facility Registry and Capacity Management
   - 4.9 Ambulance Coordination (108 Integration)
   - 4.10 Teleconsultation Integration (eSanjeevani)
   - 4.11 Notification and Alert Engine
   - 4.12 Analytics and Reporting
   - 4.13 System Administration
5. [Non-Functional Requirements](#5-non-functional-requirements)
   - 5.1 Performance Requirements
   - 5.2 Availability and Reliability
   - 5.3 Scalability
   - 5.4 Security Requirements
   - 5.5 Data Privacy and Compliance
   - 5.6 Offline and Low-Connectivity
   - 5.7 Usability and Accessibility
   - 5.8 Internationalisation and Language
   - 5.9 Maintainability
   - 5.10 Portability and Browser Compatibility
6. [External Interface Requirements](#6-external-interface-requirements)
   - 6.1 SMS Gateway Interface
   - 6.2 108 Ambulance Service (GVK EMRI)
   - 6.3 eSanjeevani Teleconsultation
   - 6.4 NIC MeghRaj Cloud Infrastructure
7. [Data Requirements](#7-data-requirements)
   - 7.1 Data Entities and Attributes
   - 7.2 Data Relationships
   - 7.3 Data Retention
   - 7.4 Data Integrity Rules
8. [System Constraints](#8-system-constraints)
9. [Assumptions and Dependencies](#9-assumptions-and-dependencies)
10. [Traceability Matrix (SRS to FRD)](#10-traceability-matrix-srs-to-frd)
11. [Appendices](#11-appendices)

---

## 1. Introduction

### 1.1 Purpose

This System Requirements Specification (SRS) defines the complete set of requirements — functional, non-functional, interface, data, and constraint — for the **Digital Hospital Referral System (DHRS)**. It is the authoritative technical specification from which the system will be designed, built, and tested.

This document is intended for:
- Software architects and developers (to design and build the system)
- QA and testing teams (to derive test cases and acceptance criteria)
- Database architects (to design the data model)
- DevOps and infrastructure teams (to plan hosting, deployment, and monitoring)
- Project managers (to define scope boundaries and validate completeness)
- Procurement and vendor evaluation teams

### 1.2 Scope

The DHRS is a **web-based application** used exclusively by **healthcare staff** at government health facilities across Telangana State, India. The system:

- Enables healthcare workers at any government facility to identify the most appropriate nearby facility for a patient's specific medical condition (**Facility Finder**)
- Enables creation of structured digital referrals addressed to the identified facility
- Automatically notifies the receiving facility of the incoming referral
- Allows the healthcare worker to trigger a bilingual (Telugu + English) SMS to the patient's mobile number with referral details
- Tracks the referral lifecycle from creation through patient arrival to clinical outcome
- Provides district and state-level analytics to health administrators
- Maintains a managed registry of all government health facilities, their capabilities, and current bed availability

The system does **not** provide:
- A patient-facing portal or mobile application
- Electronic Health Records (EHR)
- Insurance or claims processing
- Private hospital integration
- Pharmacy or supply chain management

### 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
|------|-----------|
| DHRS | Digital Hospital Referral System |
| BRD | Business Requirements Document |
| FRD | Functional Requirements Document |
| SRS | System Requirements Specification |
| PHC | Primary Health Center |
| CHC | Community Health Center |
| AH | Area Hospital |
| DH | District Hospital |
| TH | Teaching Hospital / Super Specialty Hospital |
| SC | Sub-Center |
| ANM | Auxiliary Nurse Midwife |
| ASHA | Accredited Social Health Activist |
| MO | Medical Officer |
| FDA | Facility Data Administrator |
| SUPT | Medical Superintendent |
| DHO | District Health Officer |
| SADMIN | State / System Administrator |
| OTP | One-Time Password |
| SMS | Short Message Service |
| ICD-10 | International Classification of Diseases, 10th Revision |
| ABHA | Ayushman Bharat Health Account |
| ABDM | Ayushman Bharat Digital Mission |
| FHIR | Fast Healthcare Interoperability Resources |
| DLT | Distributed Ledger Technology (TRAI's telecom registration portal) |
| GIGW | Guidelines for Indian Government Websites |
| NIC | National Informatics Centre |
| GPS | Global Positioning System |
| API | Application Programming Interface |
| REST | Representational State Transfer |
| TLS | Transport Layer Security |
| AES | Advanced Encryption Standard |
| UUID | Universally Unique Identifier |
| IST | Indian Standard Time (UTC+5:30) |
| PII | Personally Identifiable Information |

### 1.4 Document Conventions

- Requirements are numbered with a prefix indicating their category:
  - `SRS-AUTH-xx` — Authentication requirements
  - `SRS-FIND-xx` — Facility Finder requirements
  - `SRS-PAT-xx` — Patient management requirements
  - `SRS-REF-xx` — Referral management requirements
  - `SRS-SMS-xx` — Patient SMS requirements
  - `SRS-RCV-xx` — Receiving facility requirements
  - `SRS-FAC-xx` — Facility registry requirements
  - `SRS-AMB-xx` — Ambulance integration requirements
  - `SRS-ESJ-xx` — eSanjeevani integration requirements
  - `SRS-NOT-xx` — Notification requirements
  - `SRS-RPT-xx` — Reporting requirements
  - `SRS-ADM-xx` — Administration requirements
  - `SRS-NFR-xx` — Non-functional requirements
  - `SRS-INT-xx` — Interface requirements
  - `SRS-DAT-xx` — Data requirements

- **[M]** = Mandatory requirement (must be met for system acceptance)
- **[D]** = Desirable requirement (should be met but does not block acceptance)
- **[P2]** = Phase 2 requirement (not in scope for initial release)

### 1.5 References

| Document | Version |
|----------|---------|
| BRD — Digital Hospital Referral System | v1.2 |
| FRD — Digital Hospital Referral System | v1.0 |
| Digital Personal Data Protection Act, 2023 | — |
| ABDM Health Data Management Policy | Current |
| GIGW Guidelines for Indian Government Websites | v2.0 |
| TRAI Telecom Commercial Communications Regulations | Current |
| Aadhaar Act, 2016 | — |
| FHIR R4 Specification | R4 |
| MoHFW Health Records Retention Guidelines | Current |

---

## 2. Overall System Description

### 2.1 System Perspective

The DHRS is a standalone web application that operates within the Government of Telangana's health IT ecosystem. It connects to three external systems via APIs (SMS Gateway, 108 Ambulance Service, eSanjeevani) and is hosted on NIC MeghRaj government cloud infrastructure.

The system is the first digital tool in Telangana to provide healthcare workers at lower-tier facilities with structured, data-driven guidance on where to refer patients. It is intended to replace informal, paper-based referral practices.

### 2.2 System Functions (Summary)

| # | Function | Primary Users |
|---|----------|--------------|
| F1 | Facility Finder — recommend best nearby facility for a patient's condition | ASHA, MO |
| F2 | Patient Registration — create and retrieve patient records | ASHA, MO, COUNTER |
| F3 | Referral Creation — create structured digital referrals | ASHA, MO |
| F4 | Patient SMS — trigger bilingual SMS to patient/family | ASHA, MO |
| F5 | Referral Tracking — monitor referral status and outcomes | ASHA, MO |
| F6 | Receiving Facility Dashboard — manage incoming referrals | SPEC, SUPT, COUNTER |
| F7 | Facility Registry — maintain facility capability and capacity data | FDA, SUPT, SADMIN |
| F8 | Ambulance Request — request 108 ambulance for emergencies | ASHA, MO |
| F9 | Teleconsultation — consult specialist before referring | MO |
| F10 | Notifications — alert relevant parties at each referral event | System (automated) |
| F11 | Analytics — district and state-level referral reporting | DHO, SADMIN |
| F12 | Administration — manage users, facilities, mappings, audit | SADMIN, DHO |

### 2.3 User Classes and Characteristics

| User Class | Technical Proficiency | Device | Special Considerations |
|------------|-----------------------|--------|----------------------|
| ANM / ASHA | Low — basic smartphone use | Android phone, mobile browser | Telugu UI required; minimal text input; rural connectivity |
| Medical Officer (MO) | Moderate — uses smartphones daily | Android phone or facility desktop | Speed of referral creation is critical; 40–60 patients/day |
| Receiving Specialist | Moderate | Facility desktop or tablet | Needs dashboard auto-refresh; shift-based usage |
| Counter Staff | Low–Moderate | Facility desktop | Fast patient lookup by ID is critical function |
| Facility Data Administrator | Moderate | Facility desktop | Twice-daily bed update; occasional bulk import |
| Medical Superintendent | Moderate | Facility desktop or phone | Oversight dashboard; can accept/defer referrals |
| District Health Officer | Moderate | Office desktop or laptop | Monthly/weekly reporting; receives escalation alerts |
| State Admin / SADMIN | High | Office desktop | Configuration management; system-wide access |

### 2.4 Operating Environment

| Component | Specification |
|-----------|--------------|
| Hosting | NIC MeghRaj Government Cloud |
| Client Access | Web browser (no installation required) |
| Minimum browser | Chrome 90+, Firefox 88+, Samsung Internet 14+, Safari 14+ |
| Minimum screen | 360 px width (Android mobile) |
| Network | 2G/3G minimum for basic operation; offline capability for referral form |
| Operating hours | 24×7; maintenance window 12 AM – 4 AM IST |
| Time zone | All timestamps in IST (UTC+5:30) |

---

## 3. System Architecture Overview

### 3.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                                    │
│  Healthcare Staff Web Browser (Desktop / Mobile / Tablet)               │
│  Responsive Web Application — Progressive Web App (PWA) for offline     │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ HTTPS (TLS 1.2+)
┌──────────────────────────────────▼──────────────────────────────────────┐
│                     APPLICATION LAYER (NIC MeghRaj)                     │
│                                                                         │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────┐                 │
│  │  Web Server │  │  API Server  │  │  Background    │                 │
│  │  (Static    │  │  (REST APIs) │  │  Job Processor │                 │
│  │   assets,   │  │              │  │  (Notifications│                 │
│  │   PWA shell)│  │              │  │   Escalations  │                 │
│  └─────────────┘  └──────┬───────┘  │   Expiry checks│                 │
│                           │          └────────────────┘                 │
└───────────────────────────┼─────────────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────────────┐
│                        DATA LAYER (NIC MeghRaj)                         │
│                                                                         │
│  ┌──────────────────────┐    ┌──────────────────────┐                  │
│  │  Primary Relational  │    │  File / Object Store │                  │
│  │  Database            │    │  (Referral PDFs,     │                  │
│  │  (PostgreSQL)        │    │   Attachments,       │                  │
│  │  AES-256 encrypted   │    │   Import files)      │                  │
│  └──────────────────────┘    └──────────────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼──────────────────────┐
        ▼                   ▼                      ▼
┌──────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ SMS Gateway  │  │ 108 Ambulance    │  │  eSanjeevani     │
│ (TRAI/DLT    │  │ API (GVK EMRI)   │  │  API / Deep Link │
│  registered) │  └──────────────────┘  └──────────────────┘
└──────────────┘
```

### 3.2 Application Layers

| Layer | Responsibility |
|-------|---------------|
| **Presentation** | Responsive HTML/CSS/JS; Progressive Web App (PWA) shell for offline form storage; language toggle (Telugu / English) |
| **Application / API** | REST API server; business logic; authentication; role-based access enforcement; referral recommendation engine; job scheduler for notifications and escalations |
| **Data** | Relational database (all entities); object/file store (PDFs, attachments, import files); audit log store |
| **Integration** | Outbound REST clients for SMS Gateway, 108 API, eSanjeevani; inbound webhook handler for 108 dispatch status callbacks |

### 3.3 Key Design Principles

| Principle | Implication |
|-----------|-------------|
| **Offline-first for referral creation** | Referral form works without network; PWA caches form and submits on reconnect |
| **Server-side access control** | Role and facility scope enforced in API layer, not only in the UI |
| **No PII in URLs** | All patient and referral lookups via POST body or session-bound context |
| **Stateless API** | Session token passed in HTTP header; server does not maintain session state in memory |
| **Event-driven notifications** | Referral status changes emit events; background processor handles notifications, escalation timers |
| **Configuration over code** | Condition–specialty mappings, OTP expiry, stale-data thresholds, escalation timers are stored in a configuration table — SADMIN editable without deployment |

---

## 4. Functional System Requirements

### 4.1 Authentication and Session Management

#### SRS-AUTH-01 [M]
The system shall present a login page as the default unauthenticated entry point. The page shall require a 10-digit mobile number and submit a request for an OTP.

#### SRS-AUTH-02 [M]
On OTP request, the system shall:
- Validate that the mobile number is numeric, exactly 10 digits
- Validate that the number exists in the User registry with Is Active = true
- Validate that the rate limit (maximum 3 OTP requests per mobile number per 60-minute rolling window) has not been exceeded
- If all validations pass: generate a cryptographically random 6-digit numeric OTP, store it server-side with a 5-minute expiry timestamp, and dispatch it via the SMS gateway

#### SRS-AUTH-03 [M]
On OTP submission, the system shall:
- Validate that the submitted OTP matches the stored value for the mobile number
- Validate that the OTP has not expired (creation time + 5 minutes)
- Validate that fewer than 3 failed attempts have been made against this OTP instance
- If valid: create a new session token (minimum 128-bit random value), associate it with the user ID, set an inactivity expiry of 30 minutes, and return it as an HTTP-only, Secure, SameSite=Strict cookie

#### SRS-AUTH-04 [M]
The system shall invalidate an OTP instance after:
- Successful verification (one-time use), OR
- 3 consecutive failed verification attempts, OR
- Expiry of the 5-minute window

#### SRS-AUTH-05 [M]
The system shall lock an account for 60 minutes after 5 consecutive failed OTP attempts across multiple OTP instances on the same mobile number within any 60-minute window. A locked account receives an SMS notification of the lockout with the unlock time.

#### SRS-AUTH-06 [M]
The system shall expire an authenticated session after 30 minutes of inactivity. On session expiry, any subsequent API request shall return HTTP 401. The client shall redirect the user to the login page. Any referral form data in progress shall be preserved in browser local storage and restored after re-login.

#### SRS-AUTH-07 [M]
The system shall issue a new session token on each successful login (session fixation prevention). Old session tokens for the same user shall be invalidated immediately.

#### SRS-AUTH-08 [M]
All session tokens shall be transmitted exclusively via HTTP-only, Secure cookies. They shall never appear in URLs, response bodies, or JavaScript-accessible storage.

#### SRS-AUTH-09 [M]
Every API endpoint (except the OTP request and OTP verify endpoints) shall reject requests without a valid, non-expired session token with HTTP 401.

#### SRS-AUTH-10 [M]
Every API endpoint shall enforce role-based and facility-based access control server-side. A request from a valid session that lacks the required role or facility scope shall be rejected with HTTP 403.

#### SRS-AUTH-11 [P2]
The system shall support Government Employee ID + OTP as an alternative login method in Phase 2.

#### SRS-AUTH-12 [P2]
The system shall support Aadhaar eKYC-based authentication as an alternative login method in Phase 2.

---

### 4.2 User Account Management

#### SRS-USR-01 [M]
The system shall not permit self-registration. User accounts shall only be created by users with role SADMIN or DHO (DHO limited to creating accounts within their district).

#### SRS-USR-02 [M]
User account creation shall require: Full Name, Mobile Number (10 digits, unique across all users), Role (one of: ASHA, MO, SPEC, COUNTER, FDA, SUPT, DHO, SADMIN), and Assigned Facility (mandatory for all roles except DHO and SADMIN).

#### SRS-USR-03 [M]
On successful account creation, the system shall dispatch a welcome SMS to the registered mobile number containing the system URL and login instructions.

#### SRS-USR-04 [M]
A user with role SADMIN or DHO (within their district) shall be able to edit a user's name and role, deactivate an account (Is Active = false), and reactivate a deactivated account. All changes shall be written to the audit log.

#### SRS-USR-05 [M]
Deactivating a user account shall:
- Set Is Active = false; the user cannot log in
- Preserve all referral records, patient records, and audit entries associated with that user ID
- Not affect any in-progress referrals

#### SRS-USR-06 [M]
A SADMIN shall be able to view all user accounts, filterable by district, facility, role, and active status. A DHO shall see only users within their district.

#### SRS-USR-07 [M]
Each user account shall be associated with exactly one facility (except DHO and SADMIN, who are not facility-bound). All data queries for that user shall be scoped to their assigned facility unless the user holds a district or state-level role.

---

### 4.3 Facility Finder Engine

#### SRS-FIND-01 [M]
The Facility Finder shall accept the following inputs: Patient's Mandal (required), Condition or Symptom Category (required, from a configurable dropdown), ICD-10 Code (optional, alternative or additional to condition dropdown), and Urgency Level (required: Routine / Urgent / Emergency).

#### SRS-FIND-02 [M]
The system shall maintain a Condition–Specialty Mapping table that maps each Condition Label and/or ICD-10 range to one or more required Specialty IDs. This mapping shall drive the filtering logic in SRS-FIND-03.

#### SRS-FIND-03 [M]
The Facility Finder shall filter the Facility Registry and include only facilities satisfying ALL of the following conditions:
- (a) Is Active = true
- (b) Facility Tier is higher than the referring facility's tier, OR equal tier if no higher-tier facility with the required specialty exists within a configurable distance radius
- (c) Has at least one of the required specialties linked and currently marked as Active (Is Active = true in Facility_Specialty table)
- (d) Has Available Beds > 0 as per the most recent Facility Availability record — **exception:** if Urgency = Emergency, include at-capacity facilities but tag them with a high-load warning
- (e) Has a Facility Availability record updated within the past 12 hours — **exception:** include stale-data facilities but tag them with a stale data warning

#### SRS-FIND-04 [M]
The system shall calculate the straight-line distance in kilometres between the centroid GPS coordinates of the Patient's Mandal and the GPS coordinates of each candidate facility using the Haversine formula.

#### SRS-FIND-05 [M]
Filtered facilities shall be ranked:
- Primary: distance ascending (nearest first)
- Secondary (tie-break): Available Beds descending (most beds first)

The system shall return a maximum of 5 results.

#### SRS-FIND-06 [M]
If fewer than 3 results are found within the patient's district, the system shall automatically expand the search to neighbouring districts (as defined in a district-adjacency configuration table). Results from outside the patient's district shall be clearly labelled with the district name.

#### SRS-FIND-07 [M]
Each result returned by the Facility Finder shall include: Facility Name, Tier, calculated distance (km), active specialties list, available bed count, timestamp of last bed data update, full address, contact number, and a "Select for Referral" action.

#### SRS-FIND-08 [M]
If a facility's bed data is older than 12 hours, the result card shall display a warning: "Bed data last updated [N] hours ago. Confirm availability before sending patient."

#### SRS-FIND-09 [M]
If a facility has Available Beds = 0 and urgency = Emergency, the result card shall display: "This facility is currently reporting full capacity. Showing for emergency use — contact facility before sending patient."

#### SRS-FIND-10 [M]
The Condition–Specialty Mapping table shall be editable by SADMIN through the Admin panel without requiring a code deployment or application restart.

#### SRS-FIND-11 [M]
The Facility Finder shall be usable as a standalone lookup (no referral created) by ASHA and MO users. A standalone lookup shall not create any referral record or audit log entry.

#### SRS-FIND-12 [M]
When the user selects a facility via "Select for Referral", the system shall carry forward the selected facility details and the condition/specialty context to pre-populate the Referral Creation form.

#### SRS-FIND-13 [M]
The Facility Finder shall be unavailable when the browser is offline. The system shall display: "Facility search requires internet connection. You can still complete the referral form and submit when connected."

---

### 4.4 Patient Registration and Records

#### SRS-PAT-01 [M]
The system shall provide a patient search function that accepts a 10-digit mobile number or a patient name as input. Search by mobile number shall return an exact match or no result. Search by name shall return all records where the name contains the entered string (case-insensitive), limited to 20 results.

#### SRS-PAT-02 [M]
If a patient is found by search, the system shall display their record for the staff member to confirm (name, DOB, sex, village, district) before proceeding. The staff member must actively confirm the match.

#### SRS-PAT-03 [M]
New patient registration shall capture the following fields with the specified constraints:

| Field | Mandatory | Constraint |
|-------|-----------|------------|
| Full Name | Yes | 2–100 characters; letters and spaces only |
| Date of Birth | Yes | Must be a past date; calculates Age automatically |
| Sex | Yes | Enum: Male / Female / Other |
| Village | Yes | Free text; 2–100 characters |
| Mandal | Yes | Must match a valid Mandal in the selected District |
| District | Yes | Must match one of the 33 Telangana districts |
| Mobile Number | Yes | Exactly 10 numeric digits |
| Alternate Mobile | No | Exactly 10 numeric digits if provided |
| Aadhaar Number | No | Exactly 12 numeric digits; stored encrypted; displayed masked |
| ABHA ID | No | 14-digit numeric string |

#### SRS-PAT-04 [M]
If a mobile number entered during new patient registration already exists on a different patient record, the system shall alert the user: "This mobile number is already registered to [Name], DOB [date]. Is this the same person?" The user must choose: confirm (use existing record), register with a different number, or cancel.

#### SRS-PAT-05 [M]
Aadhaar numbers shall be stored encrypted (AES-256) in the database. The UI shall display only the last 4 digits in the format `XXXX-XXXX-NNNN`. The full Aadhaar number shall never appear in the UI, API responses, logs, or exported files.

#### SRS-PAT-06 [M]
Patient records shall be visible only to authenticated healthcare staff. No patient record shall be accessible without a valid session.

#### SRS-PAT-07 [M]
When viewing a returning patient's record, the system shall show a summary of previous referrals (count, dates, receiving facilities) but shall not show clinical details of referrals created by a different facility unless the viewing user is from the referring or receiving facility of those referrals.

#### SRS-PAT-08 [M]
All edits to a patient record shall be logged in the audit trail with the editor's User ID, timestamp, and a summary of changed fields.

---

### 4.5 Referral Creation and Lifecycle Management

#### SRS-REF-01 [M]
The system shall support two entry points for referral creation: (a) from the Facility Finder after selecting a facility, and (b) directly from a patient record, in which case the user selects the facility manually from the facility registry.

#### SRS-REF-02 [M]
The referral form shall capture the following fields:

**Section A — Clinical Details**

| Field | Mandatory | Constraint |
|-------|-----------|------------|
| Chief Complaint | Yes | Max 500 characters |
| Duration of Complaint | Yes | Free text; max 100 characters |
| Examination Findings | No | Max 1000 characters |
| Provisional Diagnosis | Yes | Selected from ICD-10/condition dropdown, or free text |
| Reason for Referral | Yes | Enum dropdown + optional free text for "Other" |
| Urgency Level | Yes | Enum: Routine / Urgent / Emergency |

**Section B — Receiving Facility**

| Field | Mandatory | Constraint |
|-------|-----------|------------|
| Receiving Facility | Yes | Selected from Facility Finder result or registry search |
| Required Specialty | Yes | Selected from specialty list |
| Override Reason | Conditional | Mandatory when the selected facility is not in the top 3 Finder results |

**Section C — Attachments**

| Field | Mandatory | Constraint |
|-------|-----------|------------|
| Supporting Documents | No | File types: JPG, PNG, PDF. Max 10 MB per file. Max 5 files per referral. |

#### SRS-REF-03 [M]
The referral form shall be preceded by a review screen that summarises all entered data. The user must explicitly click "Submit Referral" on the review screen to create the referral record.

#### SRS-REF-04 [M]
On submission, the system shall generate a Referral ID in the format:
```
TS-[FAC_CODE]-[YYYY]-[SEQUENCE]
```
Where FAC_CODE is the Short Code of the referring facility, YYYY is the 4-digit year of creation (IST), and SEQUENCE is a zero-padded 8-digit integer that auto-increments per facility per year, resetting to 00000001 at the start of each calendar year.

#### SRS-REF-05 [M]
When the browser is offline at the time of referral submission, the system shall generate a temporary client-side Referral ID in the format `TEMP-[UUID-v4]`, store the referral record in browser local storage (IndexedDB), and queue it for submission. On network restoration, the system shall auto-submit the queued referral, receive the server-assigned Referral ID, replace the temporary ID in all local references, and update the display.

#### SRS-REF-06 [M]
On successful referral creation, the system shall display a confirmation screen offering: "Send SMS to Patient", "Print Referral Summary (PDF)", "Request 108 Ambulance" (Emergency only), and "Back to Dashboard".

#### SRS-REF-07 [M]
The system shall generate a printable referral summary as a PDF in A4 or A5 format. The PDF shall include: DHRS header (Government of Telangana branding), Referral ID, date and time, patient demographics, referring facility and doctor name, receiving facility name, address, department, contact number, clinical summary (complaint, diagnosis, urgency, reason), instructions to present the slip at OPD, and a QR code encoding the Referral ID. The PDF shall be bilingual (Telugu and English sections side by side).

#### SRS-REF-08 [M]
The QR code in the referral PDF shall encode the Referral ID as a plain text string. Scanning the QR code in the DHRS application shall trigger a referral lookup.

#### SRS-REF-09 [M]
The system shall maintain a referral status lifecycle with the following states and permitted transitions:

| From State | To State | Trigger |
|------------|----------|---------|
| (new) | CREATED | Referral submitted |
| CREATED | ACKNOWLEDGED | Receiving facility opens the referral |
| ACKNOWLEDGED | ACCEPTED | SPEC or SUPT clicks Accept |
| ACKNOWLEDGED | DEFERRED | SPEC or SUPT clicks Defer with reason |
| ACKNOWLEDGED | REDIRECTED | SPEC or SUPT clicks Redirect with new facility |
| ACCEPTED | PATIENT_ARRIVED | Counter / SPEC / SUPT marks arrival |
| PATIENT_ARRIVED | OUTCOME_RECORDED | SPEC records outcome |
| CREATED / ACKNOWLEDGED / ACCEPTED | CANCELLED | Referring staff cancels with mandatory reason (only before PATIENT_ARRIVED) |
| ACCEPTED | EXPIRED | System auto-transitions Routine referrals not acted upon within 7 days |

#### SRS-REF-10 [M]
Every referral status transition shall be recorded in a Referral_Status_Log table with: Log ID, Referral ID, new status, changed by (User ID or SYSTEM), and timestamp.

#### SRS-REF-11 [M]
When a referral is REDIRECTED, the system shall:
- Set the original referral status to REDIRECTED
- Auto-create a new referral record copying the clinical details and patient, addressed to the new receiving facility
- Assign a new Referral ID to the new referral
- Set the new referral status to CREATED
- Notify the referring staff and the new receiving facility

#### SRS-REF-12 [M]
A referring staff member shall be able to view the detail of any referral they created, including: all field values, status history with timestamps, SMS send log, ambulance status (if requested), and outcome (once recorded). They shall not be able to edit submitted referral clinical details (read-only after submission).

#### SRS-REF-13 [M]
Routine referrals not progressing to PATIENT_ARRIVED within 7 calendar days of creation shall be auto-transitioned to EXPIRED by the background job processor. An in-app notification shall be sent to the referring staff.

---

### 4.6 Staff-Triggered Patient SMS

#### SRS-SMS-01 [M]
The system shall not send an SMS to the patient automatically at any point. All patient SMS messages shall be explicitly triggered by the logged-in healthcare staff member.

#### SRS-SMS-02 [M]
The "Send SMS to Patient" action shall be available on the referral confirmation screen immediately after referral creation, and also from the Referral Detail View at any time after creation.

#### SRS-SMS-03 [M]
Before dispatching the SMS, the system shall display a pre-send review panel showing: the recipient mobile number (pre-filled from the patient record, editable by the staff member), a full preview of the SMS content in both Telugu and English, and an option to enter an alternate number.

#### SRS-SMS-04 [M]
The SMS shall be a single message body containing both Telugu and English portions. The Telugu content shall appear first. The content shall include: patient name, Referral ID, receiving facility name and full address, department/specialty to report to, urgency level and expected timeframe guidance, receiving facility contact number, and footer identifying the Government of Telangana DHRS.

#### SRS-SMS-05 [M]
If the SMS message body exceeds 160 characters (standard SMS), the SMS gateway shall handle concatenation into multiple parts transparently. The system shall track this as a single logical SMS event.

#### SRS-SMS-06 [M]
On SMS dispatch, the system shall:
- Record an SMS_Log entry: Referral ID, triggered by (User ID), recipient number (stored masked), message content, dispatch timestamp, and delivery status (Sent / Failed)
- Display a confirmation: "SMS Sent to [masked number] at [time]" on success
- Display a failure message with Retry and "Mark as Verbally Communicated" options on failure

#### SRS-SMS-07 [M]
On SMS delivery failure, the system shall retry once automatically after 30 seconds. If the retry also fails, the staff member shall be offered: Retry again, or Mark as Verbally Communicated (which logs that the patient was informed without SMS).

#### SRS-SMS-08 [M]
The system shall permit the staff member to trigger the patient SMS multiple times for the same referral (e.g., if the patient's phone was off). Each send attempt shall be logged separately in the SMS_Log.

---

### 4.7 Receiving Facility Workflow

#### SRS-RCV-01 [M]
The system shall provide an Incoming Referrals Dashboard accessible to SPEC, COUNTER, SUPT, and SADMIN users at the receiving facility. The dashboard shall display all referrals addressed to the user's facility.

#### SRS-RCV-02 [M]
The Incoming Referrals Dashboard shall group and sort referrals as follows: Emergency referrals first (sorted by creation time, newest first), then Urgent, then Routine. Within each urgency group, referrals shall be sorted by creation timestamp descending.

#### SRS-RCV-03 [M]
The dashboard shall auto-refresh every 2 minutes. If there are any unacknowledged Emergency referrals, the browser tab title shall display a red indicator (e.g., "⚡ [N] EMERGENCY — DHRS").

#### SRS-RCV-04 [M]
The dashboard shall support filtering by status (All / Pending / Accepted / Patient Arrived / Completed), date range, and searching by Referral ID or patient name.

#### SRS-RCV-05 [M]
A SPEC or SUPT user shall be able to Accept a referral. Acceptance shall transition the referral to ACCEPTED status, log the action, and trigger an in-app notification to the referring staff member.

#### SRS-RCV-06 [M]
A SPEC or SUPT user shall be able to Defer a referral. Deferral shall require:
- A reason selected from: Specialist Unavailable / No Beds / Patient already known to another facility / Other
- Free text explanation (mandatory if reason = Other)
- Suggested alternate facility (optional but displayed as a strong prompt)
Deferral shall transition the referral to DEFERRED, log the action, and notify the referring staff member via in-app notification and SMS.

#### SRS-RCV-07 [M]
A SPEC or SUPT user shall be able to Redirect a referral. Redirect shall require:
- A new receiving facility (must differ from current; selected from facility registry)
- A mandatory reason for redirect
Redirect shall trigger the behaviour defined in SRS-REF-11.

#### SRS-RCV-08 [M]
Counter staff (COUNTER, SPEC, SUPT) shall be able to mark a patient as arrived. Patient arrival lookup shall support two methods: scanning the QR code from the printed referral PDF, and entering the Referral ID manually. The system shall display the referral summary for staff confirmation before marking arrival.

#### SRS-RCV-09 [M]
On confirming patient arrival, the system shall:
- Transition referral status to PATIENT_ARRIVED
- Record the arrival timestamp
- Send an in-app notification to the referring staff member
- Display a pre-populated OPD registration panel with the patient's demographic data (name, DOB, sex, village, district) for counter staff to use in local OPD registration

#### SRS-RCV-10 [M]
A SPEC user (treating specialist) shall be able to record the clinical outcome for a referral in PATIENT_ARRIVED status. Outcome recording shall capture: Confirmed Diagnosis (ICD-10 searchable + free text), Treatment Summary (max 2000 characters), Outcome Type (enum: Treated and Discharged / Admitted / Referred Further / Deceased), and Discharge Date (mandatory for Treated and Discharged or Admitted outcomes).

#### SRS-RCV-11 [M]
Recording the outcome shall transition the referral to OUTCOME_RECORDED (terminal state) and trigger an in-app notification to the referring staff member, making the outcome visible in their Referral Detail View.

---

### 4.8 Facility Registry and Capacity Management

#### SRS-FAC-01 [M]
The system shall maintain a Facility Registry as the authoritative master list of all government health facilities. The registry shall be the exclusive data source for the Facility Finder engine.

#### SRS-FAC-02 [M]
Each facility record shall contain: Facility ID (system-generated), Facility Name, Short Code (unique, uppercase, hyphenated), Tier (enum: SC/PHC/CHC/AH/DH/TH), District, Mandal, Full Address, GPS Latitude, GPS Longitude, Contact Number, Emergency Contact Number (optional), Total Bed Count, Is Active flag, Created By (User ID), and Created At (timestamp).

#### SRS-FAC-03 [M]
Each facility shall have a linked list of specialties (Facility_Specialty records) each with an Is Active flag, an Unavailability Reason (text), and an Expected Restoration Date.

#### SRS-FAC-04 [M]
The system shall maintain a separate Facility_Availability table with one record per update event per facility, storing: Available Beds, Occupied Beds, Updated By (User ID), and Updated At (timestamp). The Facility Finder shall use the most recent record for each facility.

#### SRS-FAC-05 [M]
FDA and SUPT users at a facility shall be able to update the facility's bed availability (occupied bed count; available beds auto-calculated as Total − Occupied) and the active/inactive status of each specialty, via a web form. The save action shall create a new Facility_Availability record and update Facility_Specialty records.

#### SRS-FAC-06 [M]
When a specialty is marked unavailable, the system shall require a reason (free text) and an expected restoration date. The Facility Finder shall exclude that specialty from matching for the period the Is Active = false flag is set.

#### SRS-FAC-07 [M]
The system shall display a stale-data warning to referrers in the Facility Finder based on the age of the most recent Facility_Availability update, according to this schedule:

| Age of last update | Warning level |
|--------------------|--------------|
| < 12 hours | None |
| 12 – 24 hours | Yellow warning label |
| > 24 hours | Orange warning label |
| > 48 hours | Red warning label |

#### SRS-FAC-08 [M]
A SADMIN shall be able to add, edit, and activate or deactivate facility records via the Admin panel. All changes shall be logged in the audit trail.

#### SRS-FAC-09 [M]
The system shall provide a bulk data import function accepting .xlsx, .xls, and .csv files up to 10 MB. The import shall:
- Parse each row against the expected column structure (defined in FRD Section 10.3)
- Validate mandatory fields, allowed enumeration values, GPS coordinate format, and duplicate Facility Name + District combinations
- Return a validation report before committing (total rows, valid rows, error rows with row number and error description)
- Allow the user to proceed with valid rows only, or cancel to fix errors and re-upload
- Write all committed rows to the Facility Registry and create an Import_Log entry

#### SRS-FAC-10 [M]
The import function shall be accessible to FDA users (for their own facility's specialty/service data) and SADMIN users (for full registry import). All imports shall be logged in Import_Log with: Log ID, file name, import type, imported by, imported at, valid row count, error row count.

---

### 4.9 Ambulance Coordination (108 Integration)

#### SRS-AMB-01 [M]
The "Request 108 Ambulance" action shall be available exclusively on referrals with Urgency = Emergency. It shall appear on the referral confirmation screen and on the Referral Detail View.

#### SRS-AMB-02 [M]
Before dispatching the ambulance request, the system shall display a confirmation panel showing: pickup location (current facility address, editable), destination (receiving facility address), patient name, and Referral ID.

#### SRS-AMB-03 [M]
On confirmation, the system shall call the GVK EMRI 108 REST API with the dispatch payload: pickup address (latitude/longitude + text address), destination address (latitude/longitude + text address), patient name, and DHRS Referral ID. The system shall apply a 10-second connection timeout and a 15-second read timeout.

#### SRS-AMB-04 [M]
On successful API response (HTTP 2xx), the system shall:
- Create an Ambulance_Request record with status = REQUESTED and requested timestamp
- Display the ambulance status panel in the Referral Detail View

#### SRS-AMB-05 [M]
On API failure (non-2xx response, timeout, or network error), the system shall:
- Log the error
- Display: "Ambulance request could not be sent automatically. Please call 108 immediately."
- Display a large "Call 108" button as a tel: 108 link
- Offer a "Mark Ambulance Arranged Manually" button that logs the action in the referral record

#### SRS-AMB-06 [M]
The system shall receive ambulance dispatch status updates via webhook callbacks from the 108 API (Dispatched / En Route / Arrived). Each callback shall update the Ambulance_Request record status and timestamp. The updated status shall be reflected in the Referral Detail View.

#### SRS-AMB-07 [D]
The system shall display an estimated time of arrival (ETA) for the ambulance if returned by the 108 API callback.

---

### 4.10 Teleconsultation Integration (eSanjeevani)

#### SRS-ESJ-01 [M]
The system shall offer a "Consult Specialist First (Teleconsult)" option to MO users on the patient record view and on the Facility Finder screen, before a physical referral is created.

#### SRS-ESJ-02 [M]
Selecting the teleconsult option shall open the eSanjeevani platform in a new browser tab using a deep link. If the eSanjeevani API supports pre-filling patient context (name, DOB, presenting complaint), the system shall pass these parameters in the deep link URL or as a session handoff token.

#### SRS-ESJ-03 [M]
After the teleconsultation, the MO shall return to DHRS and select one of two outcomes:
- "Teleconsult Done — No Referral Needed": prompts for a summary note (text area, max 1000 characters); creates a Teleconsult_Encounter record; no Referral ID is generated
- "Convert to Referral": opens the Referral Creation form with teleconsult notes pre-filled in the Examination Findings field; standard referral workflow proceeds

#### SRS-ESJ-04 [M]
A Teleconsult_Encounter record shall contain: Encounter ID (auto-generated), Patient ID, MO User ID, Specialist name (if available from eSanjeevani response), date/time, summary notes, and outcome (No Referral Needed).

#### SRS-ESJ-05 [M]
Teleconsult encounters shall be visible in the MO's activity history and counted in the state analytics dashboard (Teleconsult vs. Referral comparison metric).

---

### 4.11 Notification and Alert Engine

#### SRS-NOT-01 [M]
The system shall implement a background event processor that monitors referral status changes and time-based conditions, and dispatches notifications accordingly.

#### SRS-NOT-02 [M]
The system shall dispatch the following notifications for each event:

| Event | Recipient | Channel(s) |
|-------|-----------|------------|
| Referral CREATED (any urgency) | Receiving facility designated contact | Dashboard notification + SMS |
| Referral CREATED with Emergency urgency | Receiving facility emergency contact | Dashboard notification + SMS + Automated voice call |
| Referral ACCEPTED | Referring staff member | In-app (dashboard) notification |
| Referral DEFERRED | Referring staff member | In-app notification + SMS |
| Referral REDIRECTED | Referring staff member + New receiving facility | In-app notification + SMS |
| Referral → PATIENT_ARRIVED | Referring staff member | In-app notification |
| Referral → OUTCOME_RECORDED | Referring staff member | In-app notification |
| Referral unacknowledged > 1 hour (Routine/Urgent) | District Health Officer | SMS |
| Referral unacknowledged > 15 minutes (Emergency) | District Health Officer | SMS |
| Facilities with stale bed data (> 24 hours) | District Health Officer | Daily SMS digest at 08:00 IST |
| New user account created | New user | Welcome SMS |
| Account locked (after 5 failed OTPs) | Affected user | SMS |

#### SRS-NOT-03 [M]
In-app notifications shall be displayed in a notification centre accessible from a bell icon in the top navigation of all authenticated pages. The centre shall show: unread count as a badge, a scrollable list of the most recent 20 notifications (each linking to the relevant referral or entity), and auto-archive notifications older than 30 days.

#### SRS-NOT-04 [M]
All SMS notifications sent by the system (other than patient SMS) shall use DLT-registered templates. Templates shall be English-only, under 160 characters where possible, and follow the format defined in FRD Section 13.3.

#### SRS-NOT-05 [M]
All notification dispatch events shall be logged: event type, recipient user ID or phone number (masked), channel, template used, dispatch timestamp, and delivery status.

#### SRS-NOT-06 [M]
The escalation timers (1 hour for Routine/Urgent, 15 minutes for Emergency) shall be configurable by SADMIN without code deployment.

---

### 4.12 Analytics and Reporting

#### SRS-RPT-01 [M]
The system shall provide role-specific analytics dashboards. All dashboards shall support date range filtering (presets: Today / This Week / This Month / Last 3 Months; custom range picker).

#### SRS-RPT-02 [M]
**MO / ASHA Dashboard** shall display:
- Total referrals created this month and their status breakdown (Pending / Accepted / Arrived / Completed)
- Table of the last 10 referrals with: Referral ID, patient name, receiving facility, status, creation date
- List of DEFERRED referrals requiring action
- Feed of the last 5 referrals where outcomes have been recorded

#### SRS-RPT-03 [M]
**DHO Dashboard** shall display, scoped to the DHO's district:
- Total referrals this month by facility
- Daily referral volume trend (line chart, last 30 days)
- Urgency distribution (pie chart: Routine / Urgent / Emergency)
- Top 10 conditions driving referrals (bar chart)
- Specialty heatmap (which specialties are most requested)
- Acceptance rate by receiving facility (% Accepted / Deferred / Redirected, in a table)
- Average time from referral creation to facility acknowledgement, by facility
- List of facilities with stale bed data (last update > 12 hours)
- Escalation log (referrals that triggered DHO alerts this month)

#### SRS-RPT-04 [M]
**State Admin Dashboard** shall display all DHO-level metrics across all districts, plus:
- State-wide referral volume by district, tier, and month
- Inter-tier referral flow visualisation (Sankey/flow diagram)
- Wrong-referral rate (% deferred by receiving facility) by district
- State-wide outcome distribution (% Discharged / Admitted / Referred Further / Deceased)
- Teleconsult encounter count vs. referral count (to measure teleconsult-as-referral-avoidance)
- Facility load ranking (incoming referral volume vs. reported bed capacity)
- Side-by-side district comparison across all 33 districts

#### SRS-RPT-05 [M]
All dashboards shall support export of the currently filtered view to PDF and Excel (.xlsx) formats. Exports shall include the filter criteria and generation timestamp in the header.

#### SRS-RPT-06 [M]
Dashboard data shall be refreshed from the database on each page load or on user-initiated refresh. Near-real-time data is acceptable (data up to 5 minutes old is acceptable for non-emergency reporting).

---

### 4.13 System Administration

#### SRS-ADM-01 [M]
The system shall provide an Admin Panel accessible to SADMIN (full access) and DHO (user management for their district only).

#### SRS-ADM-02 [M]
The Admin Panel shall include the following sections: User Management, Facility Registry, Data Import, Specialty Management, Condition–Specialty Mapping, SMS Templates (read-only view), Audit Log, and System Configuration.

#### SRS-ADM-03 [M]
The System Configuration section shall allow SADMIN to edit the following without code deployment: OTP validity duration, OTP rate limit threshold, session inactivity timeout, stale-data warning thresholds (12h / 24h / 48h), escalation timers (1h / 15min), referral expiry period (7 days for Routine), and daily stale-data digest time.

#### SRS-ADM-04 [M]
The Audit Log shall record every user action in the system. Each log entry shall contain: Log ID (auto-increment), timestamp (IST), User ID, user role at time of action, facility of the user, action type (enum), entity type, entity ID, client IP address (last octet masked), and a change summary. The audit log shall be read-only — no update or delete operations shall be permitted on audit records.

#### SRS-ADM-05 [M]
The Audit Log shall be searchable and filterable by: date range, user, role, facility, and action type. SADMIN shall be able to export the filtered log to Excel.

---

## 5. Non-Functional Requirements

### 5.1 Performance Requirements

#### SRS-NFR-P01 [M]
All page loads (HTML, CSS, JS assets) shall complete within **3 seconds** on a 4G mobile connection (minimum 10 Mbps download, 5 Mbps upload, 50 ms latency).

#### SRS-NFR-P02 [M]
The Facility Finder recommendation query (database filter + distance calculation + sort) shall return results within **3 seconds** for a district with up to 500 facilities.

#### SRS-NFR-P03 [M]
The referral submission API call (create referral record + trigger facility notifications) shall respond within **5 seconds** under normal load.

#### SRS-NFR-P04 [M]
Patient search by mobile number shall return results within **1 second**. Search by name shall return results within **2 seconds**.

#### SRS-NFR-P05 [M]
The referral PDF generation shall complete and be available for download within **5 seconds** of request.

#### SRS-NFR-P06 [D]
Dashboard page loads (including data aggregation queries) shall complete within **5 seconds** for date ranges up to 3 months.

### 5.2 Availability and Reliability

#### SRS-NFR-A01 [M]
The system shall achieve **99.5% uptime** measured monthly, excluding planned maintenance windows.

#### SRS-NFR-A02 [M]
Planned maintenance windows shall be restricted to **12:00 AM – 4:00 AM IST**. Planned downtime shall be communicated to SADMIN and DHOs at least 48 hours in advance via SMS.

#### SRS-NFR-A03 [M]
The system shall implement health-check endpoints that the hosting infrastructure (NIC MeghRaj) can monitor. Unhealthy instances shall be automatically replaced within 5 minutes.

#### SRS-NFR-A04 [M]
The system shall perform automated database backups at minimum once every 24 hours. Backups shall be stored in a geographically separate location within the NIC MeghRaj infrastructure. Recovery Point Objective (RPO) shall be ≤ 24 hours. Recovery Time Objective (RTO) shall be ≤ 4 hours.

### 5.3 Scalability

#### SRS-NFR-S01 [M]
The system shall support a minimum of **500 concurrent authenticated users** without degradation in response times defined in Section 5.1.

#### SRS-NFR-S02 [M]
The system shall be capable of handling a minimum of **10,000 referral submissions per day** (based on estimated peak load from 2,600+ PHCs and 700+ CHCs statewide).

#### SRS-NFR-S03 [M]
The application server tier shall support horizontal scaling (addition of instances) without requiring application changes or downtime.

#### SRS-NFR-S04 [D]
The system shall be designed such that database read operations for analytics and Facility Finder queries can be served from a read replica to reduce primary database load.

### 5.4 Security Requirements

#### SRS-NFR-SEC01 [M]
All HTTP traffic shall be served exclusively over TLS 1.2 or higher. HTTP requests shall be redirected to HTTPS with a 301 response. HTTP Strict Transport Security (HSTS) header shall be set with a minimum max-age of 31,536,000 seconds.

#### SRS-NFR-SEC02 [M]
All data at rest in the primary database shall be encrypted using AES-256. Aadhaar numbers shall additionally be encrypted at the application layer before storage (field-level encryption).

#### SRS-NFR-SEC03 [M]
The application shall implement the following HTTP security headers on all responses: Content-Security-Policy (restrictive; no inline scripts), X-Frame-Options: DENY, X-Content-Type-Options: nosniff, Referrer-Policy: strict-origin-when-cross-origin.

#### SRS-NFR-SEC04 [M]
All API inputs shall be validated server-side. No trust shall be placed in client-side validation alone. SQL queries shall use parameterised statements exclusively. No dynamic SQL string construction from user input is permitted.

#### SRS-NFR-SEC05 [M]
File uploads (attachments to referrals and data import files) shall be: validated for file type by inspecting the file magic bytes (not only the file extension), virus-scanned before storage, and stored in an isolated object store not accessible via direct URL without an authenticated, time-limited signed URL.

#### SRS-NFR-SEC06 [M]
Mobile numbers in patient records shall be displayed in masked form (e.g., 98XXXXX456) in all screens except the SMS trigger panel, where the full number is shown only for confirmation purposes.

#### SRS-NFR-SEC07 [M]
No PII (patient name, mobile number, Aadhaar, ABHA ID) shall appear in URL path segments or query string parameters.

#### SRS-NFR-SEC08 [M]
Server-side logs shall be scrubbed of mobile numbers and Aadhaar values before writing. Logging frameworks shall be configured to redact fields matching phone number and Aadhaar patterns.

#### SRS-NFR-SEC09 [M]
All role and facility access checks shall be performed server-side for every API request. Front-end hiding of UI elements is supplementary only and shall not be the sole access control mechanism.

#### SRS-NFR-SEC10 [M]
The system shall implement rate limiting on all public-facing endpoints: OTP request endpoint: max 3 requests per mobile number per 60-minute window; Login attempt endpoint: max 10 requests per IP per minute; General API endpoints: max 100 requests per session per minute.

### 5.5 Data Privacy and Compliance

#### SRS-NFR-DP01 [M]
The system shall comply with the **Digital Personal Data Protection Act, 2023 (DPDPA)**. Patient data shall only be processed for the purpose of healthcare referral facilitation and shall not be used for any other purpose.

#### SRS-NFR-DP02 [M]
All patient records and referral records shall be retained for a minimum of **10 years** from the date of creation, as required by MoHFW Health Records guidelines.

#### SRS-NFR-DP03 [M]
The system shall register all SMS Sender IDs on the TRAI Distributed Ledger Technology (DLT) platform and use only pre-approved message templates for system-initiated SMS communications.

#### SRS-NFR-DP04 [M]
Aadhaar numbers shall be handled in compliance with the Aadhaar Act, 2016. They shall be stored only in encrypted/tokenised form. The full number shall never be logged, exported, or transmitted to third-party systems.

#### SRS-NFR-DP05 [M]
The system's API layer shall expose FHIR R4-compliant endpoints for patient and referral resources to support future integration with ABDM (Phase 2). These endpoints shall be present but may return empty or stub responses in Phase 1 if ABDM integration is not yet active.

### 5.6 Offline and Low-Connectivity

#### SRS-NFR-OFF01 [M]
The web application shall be implemented as a Progressive Web App (PWA). The PWA service worker shall cache: the application shell (HTML, CSS, JS), static assets (icons, fonts), the Referral Creation form (Sections A and B), and the patient registration form.

#### SRS-NFR-OFF02 [M]
A user with a previously authenticated session (session token stored in HTTP-only cookie) shall be able to open the cached PWA and complete a referral form while offline. The session cookie shall have a sufficient max-age to remain valid during typical offline periods (minimum 8 hours from last login).

#### SRS-NFR-OFF03 [M]
Referral form data entered offline shall be persisted to browser IndexedDB. The data shall survive browser refreshes and tab closures. Up to 10 referrals may be queued simultaneously in IndexedDB.

#### SRS-NFR-OFF04 [M]
A persistent status banner shall be displayed throughout the application when the browser is in an offline state: "You are offline — referrals will be submitted when connectivity is restored." The banner shall disappear automatically when connectivity is detected.

#### SRS-NFR-OFF05 [M]
On network restoration (detected via the browser's online event), the application shall automatically submit all queued offline referrals in FIFO order without requiring user action. The user shall be notified of each successful submission with the assigned Referral ID.

#### SRS-NFR-OFF06 [M]
The Facility Finder, analytics dashboards, user management screens, and notification centre shall not be available offline. These screens shall display an informational message when accessed without connectivity.

### 5.7 Usability and Accessibility

#### SRS-NFR-UX01 [M]
The application shall be compliant with **GIGW (Guidelines for Indian Government Websites) version 2.0**.

#### SRS-NFR-UX02 [M]
All interactive elements (buttons, links, form fields, toggles) shall have a minimum touch target size of **44 × 44 pixels**.

#### SRS-NFR-UX03 [M]
Text contrast ratio shall meet **WCAG 2.1 Level AA** minimum: 4.5:1 for normal text, 3:1 for large text (18pt+ or 14pt+ bold).

#### SRS-NFR-UX04 [M]
The application shall be fully functional at a **minimum viewport width of 360 pixels** without horizontal scrolling.

#### SRS-NFR-UX05 [M]
All form fields shall have visible, persistent labels. Placeholder text shall not serve as the only label for any field.

#### SRS-NFR-UX06 [M]
All interactive elements shall be navigable using keyboard Tab / Shift+Tab. Focus indicators shall be visible at all times (minimum 2px solid outline contrasting with background).

#### SRS-NFR-UX07 [M]
The application shall provide a high-contrast display mode, accessible from the user settings screen. In high-contrast mode, backgrounds shall be white or black and text shall be black or white respectively.

#### SRS-NFR-UX08 [M]
Referral creation shall be completable in **under 5 minutes** by a trained user (Medical Officer) on a mid-range Android phone on a 3G connection.

#### SRS-NFR-UX09 [M]
Forms shall minimise free-text input. All fields with a finite set of values (Tier, District, Mandal, Urgency, Specialty, Reason for Referral, Outcome Type) shall use dropdown or radio button controls.

### 5.8 Internationalisation and Language

#### SRS-NFR-L01 [M]
The application UI shall support two display languages: **Telugu (తెలుగు)** and **English**. All UI text — labels, buttons, menus, error messages, prompts, and page titles — shall be available in both languages.

#### SRS-NFR-L02 [M]
A language toggle shall be accessible from the top navigation on all authenticated screens. The selected language shall persist for the duration of the browser session.

#### SRS-NFR-L03 [M]
The default language displayed on first visit shall be determined by the browser's `Accept-Language` header. If the browser language is Telugu (te), the UI shall default to Telugu. All other browser languages shall default to English.

#### SRS-NFR-L04 [M]
All patient-facing SMS messages shall be bilingual: Telugu text first, followed by English text, within the same SMS body.

#### SRS-NFR-L05 [M]
The referral summary PDF shall include both Telugu and English text, displayed in parallel columns or sections.

#### SRS-NFR-L06 [M]
Dates shall be displayed in the format DD-MMM-YYYY (e.g., 29-Jun-2026) and times in 12-hour IST format (e.g., 10:34 AM IST) throughout the application.

#### SRS-NFR-L07 [D]
ICD-10 condition labels shall display Telugu translations where available alongside the English term.

### 5.9 Maintainability

#### SRS-NFR-M01 [M]
The Condition–Specialty Mapping, stale-data thresholds, escalation timers, OTP expiry, and session timeout values shall be stored in a system configuration table and editable by SADMIN via the Admin Panel — no code deployment required to change these values.

#### SRS-NFR-M02 [M]
The application shall expose a `/health` endpoint that returns HTTP 200 with a JSON body indicating the status of the application server, database connectivity, and SMS gateway connectivity. This endpoint shall not require authentication.

#### SRS-NFR-M03 [M]
Application errors and exceptions shall be logged with a stack trace, request ID, timestamp, and user session reference (user ID, not session token). Logs shall be structured (JSON) to facilitate query and monitoring.

#### SRS-NFR-M04 [D]
The codebase shall achieve a minimum of 80% unit test coverage for business logic modules (Facility Finder engine, referral status state machine, notification dispatcher, OTP service).

### 5.10 Portability and Browser Compatibility

#### SRS-NFR-BR01 [M]
The application shall be fully functional on the following browsers at their specified minimum versions:

| Browser | Minimum Version |
|---------|-----------------|
| Google Chrome | 90 |
| Mozilla Firefox | 88 |
| Samsung Internet | 14 |
| Apple Safari | 14 |

#### SRS-NFR-BR02 [M]
The application shall not require any browser plugins, extensions, or non-standard capabilities beyond a modern standards-compliant browser with JavaScript enabled.

#### SRS-NFR-BR03 [M]
The application shall function correctly on Android 8.0 (Oreo) and above, and iOS 14 and above, using the respective default and Chrome/Safari browsers.

---

## 6. External Interface Requirements

### 6.1 SMS Gateway Interface

#### SRS-INT-SMS01 [M]
The system shall integrate with a TRAI DLT-registered SMS gateway. The gateway must support: Unicode character set (for Telugu text), long SMS / concatenated SMS, and delivery status callbacks (webhooks).

#### SRS-INT-SMS02 [M]
SMS dispatch requests shall be made via HTTPS REST API (POST) to the gateway endpoint. The request shall include: sender ID (DLT-registered), recipient mobile number (with country code +91), message body (Unicode-encoded), and message template ID (for DLT compliance).

#### SRS-INT-SMS03 [M]
The gateway shall deliver a synchronous response indicating accepted/rejected, and an asynchronous delivery status callback (Delivered / Failed / Expired) to a registered DHRS webhook endpoint within 60 seconds.

#### SRS-INT-SMS04 [M]
The system shall handle gateway timeouts (connection timeout: 5 seconds; read timeout: 10 seconds). On timeout, the system shall retry once after 30 seconds. If the retry also fails, the SMS status shall be set to Failed and the user notified.

#### SRS-INT-SMS05 [M]
All SMS templates used by the system shall be pre-registered on the DLT platform with the appropriate telecom operator before go-live.

---

### 6.2 108 Ambulance Service (GVK EMRI)

#### SRS-INT-AMB01 [M]
The system shall integrate with the GVK EMRI 108 Ambulance Service via a REST API over HTTPS. API credentials shall be stored in the server-side environment configuration, never in the application codebase.

#### SRS-INT-AMB02 [M]
**Dispatch Request** — The system shall send an HTTP POST request to the 108 dispatch endpoint with the following payload:

| Field | Value Source |
|-------|-------------|
| pickup_latitude | Referring facility GPS latitude |
| pickup_longitude | Referring facility GPS longitude |
| pickup_address | Referring facility full address |
| destination_latitude | Receiving facility GPS latitude |
| destination_longitude | Receiving facility GPS longitude |
| destination_address | Receiving facility full address |
| patient_name | From patient record |
| referral_id | DHRS Referral ID |
| contact_number | Referring facility contact number |

#### SRS-INT-AMB03 [M]
**Dispatch Status Callback** — The system shall expose a secure webhook endpoint to receive status updates from the 108 system. The webhook shall accept HTTP POST with: referral_id (DHRS Referral ID), status (one of: DISPATCHED / EN_ROUTE / ARRIVED), and timestamp. The endpoint shall validate a shared secret in the request header before processing.

#### SRS-INT-AMB04 [M]
If the 108 API integration is unavailable (network error, non-2xx response, or timeout), the system shall degrade gracefully as defined in SRS-AMB-05 — displaying the manual helpline and manual logging option.

---

### 6.3 eSanjeevani Teleconsultation

#### SRS-INT-ESJ01 [M]
The system shall integrate with eSanjeevani via a deep link URL. The deep link shall open eSanjeevani in a new browser tab.

#### SRS-INT-ESJ02 [D]
If eSanjeevani provides an API for passing patient context (name, DOB, presenting complaint), the system shall pass these parameters in the deep link or via a server-to-server session handoff to pre-populate the eSanjeevani session.

#### SRS-INT-ESJ03 [M]
The system shall not depend on a callback from eSanjeevani to close the teleconsult. The MO manually returns to DHRS and selects the outcome (No Referral Needed or Convert to Referral) as defined in SRS-ESJ-03.

---

### 6.4 NIC MeghRaj Cloud Infrastructure

#### SRS-INT-NIC01 [M]
The DHRS application, database, file store, and background job processor shall be hosted exclusively on **NIC MeghRaj** Government Cloud, in compliance with Government of India data sovereignty requirements.

#### SRS-INT-NIC02 [M]
The application shall be containerised and deployable via standard container orchestration (Docker + Kubernetes or equivalent NIC-supported deployment mechanism).

#### SRS-INT-NIC03 [M]
The system shall use NIC-provided managed database services where available, and NIC-provided object storage for file attachments and referral PDFs.

---

## 7. Data Requirements

### 7.1 Data Entities and Attributes

#### SRS-DAT-01 — Patient

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| patient_id | UUID | No | Primary key; auto-generated |
| full_name | VARCHAR(100) | No | Min 2 chars |
| date_of_birth | DATE | No | Must be in past |
| sex | ENUM('Male','Female','Other') | No | — |
| village | VARCHAR(100) | No | — |
| mandal | VARCHAR(100) | No | FK to Mandal reference table |
| district | VARCHAR(100) | No | FK to District reference table |
| mobile_primary | CHAR(10) | No | Numeric; unique across patients |
| mobile_alternate | CHAR(10) | Yes | Numeric |
| aadhaar_encrypted | BYTEA | Yes | AES-256 encrypted; 12 digits |
| abha_id | CHAR(14) | Yes | Numeric |
| created_by | UUID | No | FK to User.user_id |
| created_at | TIMESTAMPTZ | No | Auto-set; IST |
| updated_by | UUID | Yes | FK to User.user_id |
| updated_at | TIMESTAMPTZ | Yes | Auto-set on update |

#### SRS-DAT-02 — Referral

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| referral_id | VARCHAR(30) | No | Primary key; format TS-FAC-YYYY-NNNNNNNN |
| patient_id | UUID | No | FK to Patient |
| referring_facility_id | UUID | No | FK to Facility |
| referring_user_id | UUID | No | FK to User |
| receiving_facility_id | UUID | No | FK to Facility |
| required_specialty_id | UUID | No | FK to Specialty |
| urgency | ENUM('Routine','Urgent','Emergency') | No | — |
| chief_complaint | TEXT | No | Max 500 chars |
| duration_of_complaint | VARCHAR(100) | No | — |
| examination_findings | TEXT | Yes | Max 1000 chars |
| provisional_diagnosis_code | VARCHAR(10) | Yes | ICD-10 code |
| provisional_diagnosis_text | VARCHAR(500) | No | Free text or ICD-10 label |
| reason_for_referral | VARCHAR(50) | No | Enum value |
| reason_other_text | TEXT | Yes | Required if reason = Other |
| override_reason | TEXT | Yes | Required if facility not in top 3 |
| current_status | ENUM (see status list) | No | Managed by status state machine |
| pdf_path | TEXT | Yes | Object store path |
| teleconsult_notes | TEXT | Yes | Populated if converted from teleconsult |
| created_at | TIMESTAMPTZ | No | Auto-set |
| updated_at | TIMESTAMPTZ | No | Auto-set on every update |

#### SRS-DAT-03 — Referral_Status_Log

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| log_id | BIGSERIAL | No | Primary key |
| referral_id | VARCHAR(30) | No | FK to Referral |
| status | VARCHAR(30) | No | New status value |
| changed_by_user_id | UUID | Yes | Null if changed by SYSTEM |
| changed_by_system | BOOLEAN | No | True for automated transitions |
| changed_at | TIMESTAMPTZ | No | Auto-set |
| notes | TEXT | Yes | E.g., deferral reason, cancellation reason |

#### SRS-DAT-04 — Facility

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| facility_id | UUID | No | Primary key |
| facility_name | VARCHAR(200) | No | — |
| short_code | VARCHAR(20) | No | Unique; uppercase; used in Referral ID |
| tier | ENUM('SC','PHC','CHC','AH','DH','TH') | No | — |
| district | VARCHAR(100) | No | FK to District reference |
| mandal | VARCHAR(100) | No | FK to Mandal reference |
| address | TEXT | No | — |
| gps_latitude | DECIMAL(9,6) | No | Valid latitude: -90 to +90 |
| gps_longitude | DECIMAL(9,6) | No | Valid longitude: -180 to +180 |
| contact_number | VARCHAR(15) | No | — |
| emergency_contact | VARCHAR(15) | Yes | — |
| total_beds | INTEGER | No | > 0 |
| is_active | BOOLEAN | No | Default true |
| created_by | UUID | No | FK to User |
| created_at | TIMESTAMPTZ | No | Auto-set |

#### SRS-DAT-05 — Facility_Availability

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| record_id | BIGSERIAL | No | Primary key |
| facility_id | UUID | No | FK to Facility |
| occupied_beds | INTEGER | No | ≥ 0 |
| available_beds | INTEGER | No | Generated: total_beds − occupied_beds |
| updated_by | UUID | No | FK to User |
| updated_at | TIMESTAMPTZ | No | Auto-set |

#### SRS-DAT-06 — Facility_Specialty

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| record_id | UUID | No | Primary key |
| facility_id | UUID | No | FK to Facility |
| specialty_id | UUID | No | FK to Specialty |
| is_active | BOOLEAN | No | Default true |
| unavailable_reason | TEXT | Yes | Required when is_active = false |
| expected_restoration_date | DATE | Yes | — |
| updated_by | UUID | No | FK to User |
| updated_at | TIMESTAMPTZ | No | Auto-set |

#### SRS-DAT-07 — Specialty

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| specialty_id | UUID | No | Primary key |
| specialty_name | VARCHAR(100) | No | Unique |
| is_active | BOOLEAN | No | Default true |

#### SRS-DAT-08 — Condition_Specialty_Map

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| map_id | UUID | No | Primary key |
| condition_label | VARCHAR(200) | No | Human-readable condition name |
| icd10_range | VARCHAR(50) | Yes | ICD-10 code or range |
| specialty_id | UUID | No | FK to Specialty |
| priority_order | INTEGER | No | Display order; lower = higher priority |
| is_active | BOOLEAN | No | Default true |

#### SRS-DAT-09 — User

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| user_id | UUID | No | Primary key |
| full_name | VARCHAR(100) | No | — |
| mobile_hash | CHAR(64) | No | SHA-256 hash of mobile number; used for login lookup |
| mobile_masked | VARCHAR(15) | No | Masked display value |
| role | ENUM (8 role codes) | No | — |
| facility_id | UUID | Yes | Null for DHO and SADMIN |
| district | VARCHAR(100) | Yes | For DHO; auto-set from facility for others |
| is_active | BOOLEAN | No | Default true |
| created_by | UUID | No | FK to User |
| created_at | TIMESTAMPTZ | No | Auto-set |
| last_login_at | TIMESTAMPTZ | Yes | Updated on each successful login |

#### SRS-DAT-10 — OTP_Record

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| otp_id | UUID | No | Primary key |
| mobile_hash | CHAR(64) | No | FK to User.mobile_hash |
| otp_hash | CHAR(64) | No | SHA-256 hash of OTP value |
| expires_at | TIMESTAMPTZ | No | created_at + 5 minutes |
| attempt_count | INTEGER | No | Default 0; max 3 |
| is_used | BOOLEAN | No | Default false |
| created_at | TIMESTAMPTZ | No | Auto-set |

#### SRS-DAT-11 — SMS_Log

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| log_id | BIGSERIAL | No | Primary key |
| referral_id | VARCHAR(30) | Yes | FK to Referral; null for system SMS |
| triggered_by_user_id | UUID | Yes | Null for automated system SMS |
| recipient_masked | VARCHAR(15) | No | Last 4 digits visible only |
| sms_type | VARCHAR(50) | No | PATIENT_REFERRAL / FACILITY_ALERT / OTP / etc. |
| template_id | VARCHAR(50) | Yes | DLT template ID |
| message_body | TEXT | No | Full message text |
| status | ENUM('Queued','Sent','Delivered','Failed') | No | — |
| dispatched_at | TIMESTAMPTZ | Yes | Set when dispatched to gateway |
| delivered_at | TIMESTAMPTZ | Yes | Set on delivery confirmation callback |

#### SRS-DAT-12 — Ambulance_Request

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| request_id | UUID | No | Primary key |
| referral_id | VARCHAR(30) | No | FK to Referral |
| status | ENUM('Requested','Dispatched','EnRoute','Arrived','Manual','Failed') | No | — |
| requested_by | UUID | No | FK to User |
| requested_at | TIMESTAMPTZ | No | Auto-set |
| dispatched_at | TIMESTAMPTZ | Yes | Set on status callback |
| arrived_at | TIMESTAMPTZ | Yes | Set on status callback |
| eta_minutes | INTEGER | Yes | From 108 API response |

#### SRS-DAT-13 — Teleconsult_Encounter

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| encounter_id | UUID | No | Primary key |
| patient_id | UUID | No | FK to Patient |
| conducted_by_user_id | UUID | No | FK to User (MO) |
| specialist_name | VARCHAR(200) | Yes | From eSanjeevani response if available |
| encounter_datetime | TIMESTAMPTZ | No | — |
| summary_notes | TEXT | Yes | Max 1000 chars |
| outcome | ENUM('NoReferralNeeded','ConvertedToReferral') | No | — |
| resulting_referral_id | VARCHAR(30) | Yes | FK to Referral; populated if ConvertedToReferral |

#### SRS-DAT-14 — Audit_Log

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| log_id | BIGSERIAL | No | Primary key |
| logged_at | TIMESTAMPTZ | No | Auto-set |
| user_id | UUID | Yes | Null for unauthenticated actions |
| user_role | VARCHAR(20) | Yes | Role at time of action |
| facility_id | UUID | Yes | Facility of user at time |
| action_type | VARCHAR(50) | No | Enum: LOGIN / LOGOUT / CREATE_REFERRAL / etc. |
| entity_type | VARCHAR(50) | Yes | Referral / Patient / Facility / User / etc. |
| entity_id | TEXT | Yes | ID of the affected record |
| ip_address_masked | VARCHAR(20) | Yes | Last octet replaced with .xxx |
| change_summary | TEXT | Yes | Human-readable change description |

#### SRS-DAT-15 — Import_Log

| Attribute | Type | Nullable | Constraints |
|-----------|------|----------|-------------|
| log_id | UUID | No | Primary key |
| import_type | VARCHAR(50) | No | Facility / Specialty / ConditionMap |
| file_name | VARCHAR(255) | No | Original uploaded file name |
| imported_by | UUID | No | FK to User |
| imported_at | TIMESTAMPTZ | No | Auto-set |
| total_rows | INTEGER | No | — |
| valid_rows | INTEGER | No | — |
| error_rows | INTEGER | No | — |
| error_report_path | TEXT | Yes | Object store path to downloadable error report |

### 7.2 Data Relationships (Key)

```
Patient ──< Referral (one patient, many referrals)
Facility ──< Referral (as referring_facility and as receiving_facility)
Facility ──< Facility_Availability (one facility, many availability records over time)
Facility ──< Facility_Specialty ──> Specialty
Specialty ──< Condition_Specialty_Map
Referral ──< Referral_Status_Log
Referral ──< SMS_Log (patient SMS)
Referral ──< Ambulance_Request
Patient ──< Teleconsult_Encounter
User ──< Referral (as referring_user)
User ──< Facility_Availability (as updated_by)
User ──< Audit_Log
```

### 7.3 Data Retention

| Data Type | Retention Period | Policy |
|-----------|-----------------|--------|
| Patient records | Minimum 10 years | MoHFW guidelines |
| Referral records and attachments | Minimum 10 years | MoHFW guidelines |
| Audit Log entries | Minimum 7 years | Compliance |
| SMS Log entries | 2 years | Operational |
| OTP records | 24 hours after expiry | Security hygiene |
| Facility availability history | 2 years | Analytics |
| Import logs | 5 years | Compliance |

### 7.4 Data Integrity Rules

| Rule | Description |
|------|-------------|
| Referral ID uniqueness | Referral IDs are globally unique; sequence reset per facility per year |
| Status state machine | Referral status transitions are enforced server-side; invalid transitions rejected with HTTP 409 |
| Facility tier referral direction | A referral's receiving facility tier must be ≥ the referring facility tier; override allowed with reason |
| Aadhaar field level encryption | Aadhaar values must be encrypted before INSERT/UPDATE; decryption only for masked display |
| Mobile number hashing | Mobile numbers stored as SHA-256 hash in User table; full number never stored in plaintext in any table |
| Bed count arithmetic | available_beds = total_beds − occupied_beds; enforced as a database computed column |
| Cascade deactivation | Deactivating a facility does not cascade to associated referral records |

---

## 8. System Constraints

| Constraint | Detail |
|------------|--------|
| Hosting | NIC MeghRaj Government Cloud exclusively; no commercial public cloud |
| Authentication Phase 1 | Mobile number + OTP only; no Employee ID or Aadhaar eKYC |
| Patient access | No patient-facing portal or app in Phase 1 |
| Bed data source | Manual entry only in Phase 1; no automated HMIS feed |
| Private hospitals | Excluded from facility registry and referral system |
| Inter-state referrals | Not supported in Phase 1 |
| Budget | Subject to Government of Telangana procurement approval |
| Language | Telugu and English in Phase 1; Urdu in a future phase |
| Internet | System must tolerate 2G/3G connectivity for core referral creation workflow |

---

## 9. Assumptions and Dependencies

### Assumptions

| # | Assumption |
|---|-----------|
| A1 | PHC and above facilities have at least intermittent 2G/3G internet connectivity during operational hours |
| A2 | Sub-center ANMs access the system via a shared PHC device or their personal smartphone |
| A3 | Each facility will designate at least one Facility Data Administrator who will be trained and committed to twice-daily bed updates |
| A4 | GPS coordinates for all Telangana government health facilities are available in a structured form (even if approximate), or can be gathered during onboarding field visits |
| A5 | GVK EMRI (108 Ambulance Service) will provide a working REST API for ambulance dispatch, or will commit to developing one for this integration |
| A6 | NIC MeghRaj cloud provides sufficient compute, storage, and network capacity for the DHRS workload |
| A7 | The State Health Department will provide an initial dataset of facilities (name, tier, district, address, specialties) in Excel or CSV format for onboarding data migration |
| A8 | eSanjeevani provides a stable deep-link URL scheme for session handoff from DHRS |
| A9 | TRAI DLT registration for all required SMS sender IDs and templates will be completed before go-live |
| A10 | Healthcare staff users have access to a mobile phone capable of receiving SMS for OTP |

### Dependencies

| # | Dependency | Risk if Not Met |
|---|-----------|-----------------|
| D1 | NIC MeghRaj environment provisioned and configured | Deployment blocked |
| D2 | SMS gateway contract and DLT registration complete | OTP and notifications blocked |
| D3 | 108 API available from GVK EMRI | Ambulance integration unavailable; fallback to manual |
| D4 | eSanjeevani deep-link specification provided by NHA | Teleconsult integration unavailable |
| D5 | Initial facility data provided by State Health Department | Facility Finder will have no data at launch |
| D6 | District–Mandal geographic data available (for distance calculation) | Facility Finder ranking unavailable |

---

## 10. Traceability Matrix (SRS to FRD)

| SRS Requirement | FRD Source |
|-----------------|-----------|
| SRS-AUTH-01 to SRS-AUTH-12 | FRD Module 1, Section 4.1 |
| SRS-USR-01 to SRS-USR-07 | FRD Module 1, Sections 4.2, 4.3 |
| SRS-FIND-01 to SRS-FIND-13 | FRD Module 2, Sections 5.1–5.4 |
| SRS-PAT-01 to SRS-PAT-08 | FRD Module 3, Sections 6.1–6.4 |
| SRS-REF-01 to SRS-REF-13 | FRD Module 4, Sections 7.1–7.6 |
| SRS-SMS-01 to SRS-SMS-08 | FRD Module 5, Sections 8.1–8.4 |
| SRS-RCV-01 to SRS-RCV-11 | FRD Module 6, Sections 9.1–9.4 |
| SRS-FAC-01 to SRS-FAC-10 | FRD Module 7, Sections 10.1–10.4 |
| SRS-AMB-01 to SRS-AMB-07 | FRD Module 8, Sections 11.1–11.2 |
| SRS-ESJ-01 to SRS-ESJ-05 | FRD Module 9, Sections 12.1–12.2 |
| SRS-NOT-01 to SRS-NOT-06 | FRD Module 10, Sections 13.1–13.3 |
| SRS-RPT-01 to SRS-RPT-06 | FRD Module 11, Sections 14.1–14.4 |
| SRS-ADM-01 to SRS-ADM-05 | FRD Module 12, Sections 15.1–15.2 |
| SRS-NFR-P01 to SRS-NFR-P06 | FRD Section 16 (Cross-Cutting Concerns) + BRD NFRs |
| SRS-NFR-A01 to SRS-NFR-A04 | BRD NFRs — Availability |
| SRS-NFR-S01 to SRS-NFR-S04 | BRD NFRs — Scalability |
| SRS-NFR-SEC01 to SRS-NFR-SEC10 | FRD Section 16.3 — Data Privacy and Security |
| SRS-NFR-DP01 to SRS-NFR-DP05 | FRD Section 16.3 + BRD Section 15 |
| SRS-NFR-OFF01 to SRS-NFR-OFF06 | FRD Section 16.1 — Offline Support |
| SRS-NFR-UX01 to SRS-NFR-UX09 | FRD Section 16.4 — Accessibility |
| SRS-NFR-L01 to SRS-NFR-L07 | FRD Section 16.2 — Language Support |
| SRS-NFR-BR01 to SRS-NFR-BR03 | BRD NFRs — Browser Support |
| SRS-INT-SMS01 to SRS-INT-SMS05 | FRD Module 10; BRD Section 14 |
| SRS-INT-AMB01 to SRS-INT-AMB04 | FRD Module 8 |
| SRS-INT-ESJ01 to SRS-INT-ESJ03 | FRD Module 9 |
| SRS-INT-NIC01 to SRS-INT-NIC03 | BRD Section 14 |
| SRS-DAT-01 to SRS-DAT-15 | FRD Section 13 (Data Requirements) |

---

## 11. Appendices

### Appendix A — Referral Status State Machine (Formal Definition)

| State | Terminal? | Permitted Transitions | Triggered By |
|-------|-----------|----------------------|--------------|
| CREATED | No | → ACKNOWLEDGED, → CANCELLED | System (on first view by receiver), Staff |
| ACKNOWLEDGED | No | → ACCEPTED, → DEFERRED, → REDIRECTED, → CANCELLED | SPEC / SUPT, Staff |
| ACCEPTED | No | → PATIENT_ARRIVED, → CANCELLED, → EXPIRED | Counter/SPEC/SUPT, Staff, System |
| DEFERRED | No | → (no further transition in DHRS; referring staff creates new referral) | — |
| REDIRECTED | Yes | None | — |
| PATIENT_ARRIVED | No | → OUTCOME_RECORDED | SPEC |
| OUTCOME_RECORDED | Yes | None | — |
| CANCELLED | Yes | None | — |
| EXPIRED | Yes | None | — |

### Appendix B — Referral Urgency Response Matrix

| Urgency | Notification on Submit | Escalation Timer | Facility Finder Behaviour |
|---------|----------------------|-----------------|--------------------------|
| Routine | Dashboard + SMS to facility | 1 hour to DHO if unacknowledged | Excludes at-capacity facilities |
| Urgent | Dashboard + SMS to facility | 1 hour to DHO if unacknowledged | Excludes at-capacity facilities |
| Emergency | Dashboard + SMS + Voice call to emergency contact | 15 minutes to DHO if unacknowledged | Includes at-capacity facilities (tagged) |

### Appendix C — Configurable System Parameters

All values are defaults. SADMIN can edit via Admin Panel → System Configuration.

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| otp_validity_minutes | 5 | OTP expiry duration |
| otp_max_requests_per_hour | 3 | Rate limit per mobile number |
| otp_max_attempts | 3 | Failed attempts before OTP invalidated |
| account_lockout_attempts | 5 | Failed OTP instances before account lock |
| account_lockout_duration_minutes | 60 | Duration of account lockout |
| session_inactivity_timeout_minutes | 30 | Idle session expiry |
| stale_data_warning_hours | 12 | Yellow warning threshold |
| stale_data_orange_hours | 24 | Orange warning + DHO digest |
| stale_data_red_hours | 48 | Red warning |
| escalation_timer_routine_urgent_minutes | 60 | Unacknowledged escalation for Routine/Urgent |
| escalation_timer_emergency_minutes | 15 | Unacknowledged escalation for Emergency |
| referral_expiry_days_routine | 7 | Auto-EXPIRED transition for Routine referrals |
| daily_digest_time_ist | 08:00 | Time for stale-data DHO SMS digest |
| finder_max_results | 5 | Max results returned by Facility Finder |
| finder_expand_district_threshold | 3 | Expand to neighbouring districts if fewer than N results |

---

*End of Document*

---

*This SRS is a draft for review by the Department of Health, Medical and Family Welfare, Government of Telangana, NIC, and the technical implementation team. This document constitutes the formal technical specification for Phase 1 development. Requirements marked [P2] are deferred to Phase 2 and are not part of the Phase 1 development scope.*
