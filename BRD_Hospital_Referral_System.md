# Business Requirements Document (BRD)
## Digital Hospital Referral System — Rural Patients, Government Hospitals
### Telangana State Health Facility Model (Reference Implementation)

---

**Document Version:** 1.2
**Date:** June 29, 2026
**Status:** Draft for Review
**Prepared For:** Department of Health, Medical and Family Welfare, Telangana

---

## Revision History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-06-29 | Initial draft |
| 1.1 | 2026-06-29 | Authentication updated to Mobile + OTP; bed data set to manual entry; patient portal removed |
| 1.2 | 2026-06-29 | Bed data provision updated to include manual input and data migration; SMS clarified as staff-triggered (not automatic); core purpose of referral system re-defined as facility finder and recommendation engine; all sections revised accordingly |

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [Stakeholders](#4-stakeholders)
5. [Telangana Health Facility Structure (Reference Model)](#5-telangana-health-facility-structure-reference-model)
6. [Current Process and Pain Points](#6-current-process-and-pain-points)
7. [Proposed Solution Overview](#7-proposed-solution-overview)
8. [Business Requirements](#8-business-requirements)
9. [Functional Requirements](#9-functional-requirements)
10. [Non-Functional Requirements](#10-non-functional-requirements)
11. [User Roles and Personas](#11-user-roles-and-personas)
12. [Key Workflows](#12-key-workflows)
13. [Data Requirements](#13-data-requirements)
14. [Integration Requirements](#14-integration-requirements)
15. [Compliance and Regulatory Requirements](#15-compliance-and-regulatory-requirements)
16. [Assumptions and Constraints](#16-assumptions-and-constraints)
17. [Success Metrics / KPIs](#17-success-metrics--kpis)
18. [Out of Scope](#18-out-of-scope)
19. [Open Questions](#19-open-questions)
20. [Appendices](#20-appendices)

---

## 1. Executive Summary

Telangana has approximately **56% of its population living in rural areas**, many of whom depend exclusively on Government health facilities for medical care. The public health infrastructure is organized in a clear six-tier hierarchy — from Sub-Centers at the village level to Super Specialty Teaching Hospitals — but the process of referring a patient from a lower-tier facility to an appropriate higher-tier facility is almost entirely **paper-based, informal, and unguided**.

The core problem is not just that referrals are on paper. It is that the **healthcare worker at the first point of contact has no reliable way to know which nearby facility is best suited to treat a given patient's condition** — which facility has the right specialist, adequate capacity, and is geographically accessible for a rural patient.

This document defines the business requirements for a **Digital Hospital Referral System (DHRS)** — a web-based platform used exclusively by **healthcare staff** at government health facilities. Its primary function is to **recommend the most appropriate nearby facility** for a given patient's condition, and to allow the healthcare professional to formally refer the patient to that facility and communicate the details to the patient via SMS.

The platform is designed around the Telangana State health facility model and is intended to be scalable to other states over time.

---

## 2. Problem Statement

When a patient visits a rural health facility — a Sub-Center, PHC, or CHC — with a condition that the facility cannot handle, the healthcare worker faces a fundamental knowledge gap:

> *"Which nearby facility should I send this patient to? Who has the right doctor? Who has beds? Who can actually treat this condition?"*

Today, that question is answered by guesswork, personal contacts, and habit. The result is:

- **Patients are sent to the wrong facility** — often the nearest district hospital by default, regardless of whether it has the required specialty, turning the patient away after a long and costly journey.
- **Referrals are paper slips** — handwritten, easily lost, carrying no guarantee that the receiving facility was informed or prepared.
- **The receiving facility is caught off guard** — no advance notification means walk-in overload at district hospitals, while other nearby facilities may be underutilized.
- **The referring worker has no feedback** — once the patient leaves, there is no way to know if they arrived, were treated, or what the outcome was.
- **Patients bear the full burden** — rural patients, often poor and with limited literacy, are sent to unknown hospitals without knowing which department to go to, who to contact, or what to expect.
- **No data exists to fix the system** — because referrals are informal and paper-based, health administrators have no visibility into referral patterns, unmet demand, or under-resourced facilities.

---

## 3. Objectives

| # | Objective |
|---|-----------|
| O1 | Give healthcare workers at any government facility a tool to identify the **best nearby facility** that can diagnose or treat a patient's specific condition |
| O2 | Enable a formal, structured digital referral to be created and sent to the chosen facility |
| O3 | Allow healthcare staff to trigger an **SMS to the patient** with referral details — facility name, address, department, and referral ID |
| O4 | Notify the receiving facility in advance so they can prepare for the patient |
| O5 | Enable the referring staff member to track referral status and view outcome once recorded |
| O6 | Provide district and state health administrators with referral data for planning and oversight |
| O7 | Build and maintain an accurate registry of all government facilities, their capabilities, and their current capacity — with provision for both manual data entry and data migration from any existing source |

---

## 4. Stakeholders

| Stakeholder | Role in the System |
|-------------|-------------------|
| **Rural Patient** | End beneficiary; does not access the system; receives referral details via SMS triggered by healthcare staff |
| **ASHA Worker / ANM** | First point of contact at village/sub-center level; may use the system to look up appropriate facilities or initiate a referral |
| **Medical Officer (PHC/CHC)** | Primary referrer; uses the system to find appropriate facilities and create formal referrals |
| **Nursing Staff / Paramedics** | Support referral initiation at facilities where a doctor may not be immediately available |
| **Specialist / Receiving Doctor** | Views incoming referrals; marks patient arrival; records clinical outcome |
| **Front Desk / Counter Staff (Receiving Facility)** | Retrieves referral record by ID; registers patient without re-entry of data |
| **Facility Data Administrator** | Authorized person who updates facility bed availability and service status (manual entry); may also perform initial data migration |
| **Medical Superintendent** | Facility head; oversees incoming referral load and acknowledgement |
| **District Health Officer (DHO)** | Monitors referral trends and facility performance at district level |
| **State Health Department** | Policy oversight; state-wide analytics and resource planning |
| **System Administrator (NIC / IT)** | Manages user accounts, facility registry, and platform operations |
| **108 Ambulance Service** | Receives ambulance dispatch requests for emergency referrals |

---

## 5. Telangana Health Facility Structure (Reference Model)

Telangana's public health system follows a well-defined six-tier hierarchy. The DHRS encodes this structure to drive facility recommendations — a referral always moves upward (or laterally to a peer with required capability), never downward.

```
LEVEL 1 — Sub-Center (SC)
  ├── Coverage: ~5,000 population | Village level
  ├── Staff: ANM, Male Health Worker
  ├── Capabilities: ANC, immunization, basic first aid, health education
  └── Refers to: PHC (Level 2)

LEVEL 2 — Primary Health Center (PHC)
  ├── Coverage: ~30,000 population | Mandal level
  ├── Staff: Medical Officer (MBBS), Staff Nurse, Lab Technician
  ├── Capabilities: OPD, basic lab, normal deliveries, minor procedures
  └── Refers to: CHC (Level 3) or Area Hospital (Level 4)

LEVEL 3 — Community Health Center (CHC) / Urban PHC
  ├── Coverage: ~1,00,000 population | Block level
  ├── Staff: Specialists (Surgeon, OBG, Physician, Pediatrician)
  ├── Capabilities: 30-bed inpatient, C-section, X-ray, blood bank
  └── Refers to: Area Hospital (Level 4) or District Hospital (Level 5)

LEVEL 4 — Area Hospital (AH)
  ├── Coverage: ~5,00,000 population | Sub-district
  ├── Capabilities: 100–200 beds, multi-specialty OPD, ICU, surgery
  └── Refers to: District Hospital (Level 5) or Teaching Hospital (Level 6)

LEVEL 5 — District Hospital (DH)
  ├── Coverage: District level
  ├── Capabilities: 200–500 beds, full specialist cover, blood bank, NICU
  └── Refers to: Teaching / Super Specialty Hospital (Level 6)

LEVEL 6 — Teaching Hospital / Super Specialty Hospital
  ├── Examples: Gandhi Hospital, Niloufer, Osmania General, NIMS, TIMS
  ├── Coverage: State level
  └── Capabilities: All super-specialties, transplant, research
```

> Telangana has 33 districts, 584 Mandals, approximately 2,600 PHCs, 700 CHCs, and multiple teaching hospitals concentrated in Hyderabad and Warangal.

---

## 6. Current Process and Pain Points

### As-Is Referral Flow

```
Patient arrives at SC / PHC with a condition beyond its capacity
                    |
Healthcare worker assesses the patient
                    |
Decides a referral is needed (based on personal knowledge/habit)
                    |
Writes a referral slip — handwritten, no standard format
                    |
Patient travels to a facility (usually the nearest district hospital)
                    |
Patient arrives, re-registers at OPD — receiving facility had no prior notice
                    |
Waits in general queue — may or may not reach the right department
                    |
May be turned away if the required specialist is unavailable
                    |
Referring healthcare worker receives no information on what happened
```

### Pain Points Summary

| Pain Point | Consequence |
|------------|-------------|
| No knowledge of which nearby facility has the required specialist | Patient sent to wrong facility; turned away after long journey |
| No knowledge of bed availability or current facility load | Patients arrive at an overloaded or under-equipped facility |
| Paper referral slips — no standard format, easily lost | Clinical information not communicated; redundant investigations at receiving facility |
| Receiving facility has no advance notice | Walk-in overload; emergency cases not pre-prepared |
| Patient has no clear guidance on where to go, which department, who to contact | Confusion, wasted trips, additional financial burden on rural patient |
| No feedback loop for referring worker | Cannot learn from outcomes; cannot improve referral decisions |
| No aggregate data for administrators | Cannot identify demand patterns, resource gaps, or underutilized facilities |

---

## 7. Proposed Solution Overview

The **Digital Hospital Referral System (DHRS)** is a **web-based application** used by **healthcare staff only**. It has two core functions:

**Core Function 1 — Facility Finder / Recommendation Engine**
Given a patient's condition and location, the system identifies and ranks the most appropriate nearby government facility that has the required specialty, is currently operational, and has available capacity. This is the primary value the system delivers — answering the question *"Where should I send this patient?"* with evidence rather than guesswork.

**Core Function 2 — Digital Referral and Communication**
Once the healthcare worker selects the facility, the system creates a formal digital referral, notifies the receiving facility, and allows the staff member to trigger an SMS to the patient with all necessary details.

### Platform Components

| Component | Description |
|-----------|-------------|
| **Facility Finder** | Search and recommendation tool — staff inputs patient condition/symptoms; system returns ranked list of nearby capable facilities |
| **Referral Creation** | Structured form to record clinical details, generate a unique Referral ID, and dispatch the referral to the receiving facility |
| **Staff-Triggered Patient SMS** | Healthcare worker reviews and triggers an SMS to the patient's/family's mobile — the message contains facility name, address, department, referral ID, and contact number in Telugu and English |
| **Receiving Facility Dashboard** | Web dashboard for receiving facility staff to view, acknowledge, and manage incoming referrals |
| **Facility Registry and Capacity Management** | Admin-maintained registry of all facilities, their capabilities, bed totals, and current availability — supports both manual data entry and bulk data migration |
| **Referral Tracking and Outcome Recording** | Status tracking from referral creation through patient arrival to outcome |
| **Analytics Dashboard** | District and state-level reporting on referral volumes, trends, facility load, and outcomes |
| **108 Ambulance Integration** | One-click ambulance request for emergency referrals |
| **eSanjeevani Integration** | Option to attempt teleconsultation before committing to a physical referral |

> **Access model:** Healthcare staff access all components via a responsive web browser — desktop or mobile. Patients have no login or portal access. Patient communication is via SMS only, sent by the healthcare professional using the system.

---

## 8. Business Requirements

### BR-01: Facility Recommendation as the Primary Feature
The system's primary function shall be to help a healthcare worker at any government facility identify the **most appropriate nearby facility** to which a patient should be referred. The recommendation shall be based on: the patient's presenting condition, the specialist or diagnostic service required, the geographic proximity to the patient, and the current capacity status of candidate facilities.

### BR-02: Digital Referral Creation
The system shall allow any authorized healthcare staff member to create a structured digital referral record capturing clinical details, the selected receiving facility, and urgency level.

### BR-03: Staff-Triggered SMS to Patient
The system shall allow the healthcare professional to review and **manually trigger** an SMS to the patient's or family member's registered mobile number. The SMS shall be bilingual (Telugu + English) and shall contain: Referral ID, receiving facility name and address, department to report to, urgency guidance, and the receiving facility's contact number.

> The SMS is not sent automatically. The staff member explicitly initiates it after verifying the patient's contact details, ensuring the right person receives the right information.

### BR-04: Advance Notification to Receiving Facility
Upon referral submission, the system shall automatically notify the receiving facility via their dashboard and an SMS to the facility's designated contact, so they can prepare for the patient's arrival.

### BR-05: Facility and Capability Registry
The system shall maintain an accurate, centrally managed registry of all government health facilities in Telangana, including: tier, district, mandal, address, GPS coordinates, available specialties and diagnostic services, total bed count, and operational status.

### BR-06: Facility Data Management — Manual Entry and Data Migration
Since no existing database of facility bed availability exists, the system shall provide:
- A web interface for **authorized Facility Data Administrators** to manually enter and update bed counts and service availability on an ongoing basis
- A **bulk data import / migration facility** to load facility master data (names, addresses, tiers, specialties, coordinates) from any structured source (Excel, CSV, or existing government datasets) that may be available at onboarding

### BR-07: Authentication — Mobile Number + OTP (Phase 1)
Healthcare professionals shall authenticate using their registered mobile number and a one-time password (OTP) sent via SMS. Mobile numbers must be registered in the system by an authorized System Administrator — users cannot self-register. Future phases will support Employee ID + OTP and Aadhaar eKYC.

### BR-08: Role-Based Access Control
Access to system functions shall be governed by assigned roles. Different roles see different views and have different permissions aligned to their responsibility in the referral workflow.

### BR-09: Referral Tracking and Outcome Capture
The system shall track each referral from creation through outcome. The referring staff member shall be able to see when the referral was acknowledged by the receiving facility, when the patient arrived, and what the clinical outcome was (once recorded by the receiving facility).

### BR-10: Reporting and Analytics
The system shall provide role-appropriate dashboards and reports — individual referral history for doctors, district-level performance metrics for DHOs, and state-wide analytics for the Health Department.

### BR-11: Low-Connectivity Resilience
The web application shall be designed to support users in areas with poor internet connectivity, allowing referral forms to be composed without a live connection and submitted when connectivity is restored.

---

## 9. Functional Requirements

### 9.1 Authentication and User Management

| ID | Requirement |
|----|-------------|
| FR-AUTH-01 | **Phase 1:** Users authenticate with a registered mobile number + OTP delivered via SMS |
| FR-AUTH-02 | OTP shall be valid for 5 minutes; the system shall enforce a rate limit of 3 OTP requests per mobile number per hour |
| FR-AUTH-03 | Mobile numbers are registered by a System Administrator or District Admin — no self-registration is permitted |
| FR-AUTH-04 | Each user account is linked to a specific facility and role; a user cannot access data for facilities outside their assignment unless they hold a DHO or State Admin role |
| FR-AUTH-05 | Sessions shall time out after 30 minutes of inactivity |
| FR-AUTH-06 | **Phase 2 (future):** Login shall additionally support Government Employee ID + OTP and Aadhaar-based eKYC |

### 9.2 Facility Finder (Core Feature)

| ID | Requirement |
|----|-------------|
| FR-FIND-01 | Staff selects or types a patient's presenting condition or symptom category; the system maps this to one or more required specialties or diagnostic services |
| FR-FIND-02 | System filters the facility registry to facilities that: (a) are at a higher or equal tier to the referring facility with the required capability, (b) have the required specialty listed as currently active, and (c) have not been marked as at-capacity by their Facility Data Administrator |
| FR-FIND-03 | Filtered facilities are ranked by: geographic distance from the patient's mandal/village (primary) → available bed count as last reported (secondary) |
| FR-FIND-04 | For each recommended facility, the system displays: facility name, tier level, distance from patient's location, available specialties, last-reported bed availability, facility address, and contact number |
| FR-FIND-05 | Staff can also search for a specific facility by name or location if they wish to refer to a facility not in the top recommendations |
| FR-FIND-06 | The condition-to-specialty mapping table shall be configurable by authorized State Admin users without requiring a code change or deployment |
| FR-FIND-07 | If no suitable facility is found within the patient's district, the system shall broaden the search to neighboring districts and indicate this to the user |

### 9.3 Patient Registration

| ID | Requirement |
|----|-------------|
| FR-PAT-01 | Patient identity is captured using name + date of birth + mobile number as the primary combination; Aadhaar and ABHA ID are optional additional identifiers |
| FR-PAT-02 | If a patient record matching the mobile number or Aadhaar already exists, demographic details are auto-populated for confirmation |
| FR-PAT-03 | Minimum data captured at registration: Name, Age, Sex, Village, Mandal, District, Mobile Number (patient, family member, or accompanying ASHA worker) |
| FR-PAT-04 | Aadhaar number is optional and shall never be displayed in full — stored and displayed in masked form |
| FR-PAT-05 | Patient records are visible only to authorized healthcare staff; no patient-facing access exists |

### 9.4 Referral Creation

| ID | Requirement |
|----|-------------|
| FR-REF-01 | Referral form captures: Chief Complaint, Clinical Examination Findings, Provisional Diagnosis (ICD-10 code or symptom category), Reason for Referral, Urgency Level (Routine / Urgent / Emergency), and selected receiving facility |
| FR-REF-02 | Staff can attach supporting documents — lab reports, X-ray images, or photographs — to the referral record (image or PDF, max 10 MB per attachment) |
| FR-REF-03 | On submission, the system generates a unique Referral ID in the format `TS-[FACILITY_CODE]-[YYYY]-[SEQUENCE]` (e.g., `TS-PHC-NLG-2026-00012345`) |
| FR-REF-04 | A printable referral summary (PDF) is generated that the patient can carry as a physical backup |
| FR-REF-05 | If a Facility Finder search was conducted before referral creation, the selected facility and condition details pre-populate the referral form |
| FR-REF-06 | Referral form must be fully usable on a mobile browser without horizontal scrolling |

### 9.5 Staff-Triggered SMS to Patient

| ID | Requirement |
|----|-------------|
| FR-SMS-01 | After referral creation, the system presents the healthcare professional with a **"Send SMS to Patient"** action — the SMS is not sent automatically |
| FR-SMS-02 | Before sending, the staff member confirms or edits the patient's/family's mobile number to ensure the right recipient |
| FR-SMS-03 | The SMS content shall include, in both **Telugu and English** within the same message: Referral ID, Receiving facility name and full address, Department / specialty to report to, Urgency level and expected timeframe, Facility contact number |
| FR-SMS-04 | The staff member can choose to send the SMS to an alternate number (e.g., ASHA worker's phone if the patient has no mobile) |
| FR-SMS-05 | The system logs the SMS send event (timestamp, recipient number, status: Sent / Failed) against the referral record |
| FR-SMS-06 | If the SMS delivery fails, the system alerts the staff member and provides the option to retry or note it as verbally communicated |

### 9.6 Receiving Facility Notification

| ID | Requirement |
|----|-------------|
| FR-RCV-NOT-01 | Upon referral submission, the system automatically sends a dashboard notification and an SMS to the receiving facility's designated contact number |
| FR-RCV-NOT-02 | For Emergency urgency referrals, an automated voice call alert is placed to the receiving facility's emergency contact number in addition to SMS |
| FR-RCV-NOT-03 | If a referral remains unacknowledged for more than 1 hour (Routine / Urgent) or 15 minutes (Emergency), an escalation SMS is sent to the District Health Officer |

### 9.7 Receiving Facility Workflow

| ID | Requirement |
|----|-------------|
| FR-RCV-01 | Receiving facility staff can view all incoming referrals in their dashboard, categorized as: Pending Acknowledgement / Accepted / Patient Arrived / Outcome Recorded |
| FR-RCV-02 | A receiving doctor or Medical Superintendent can: **Accept** the referral, **Defer** it with a mandatory reason and alternate facility suggestion, or **Redirect** it to another facility with a reason |
| FR-RCV-03 | Counter staff can retrieve a patient's referral record by entering the Referral ID — this pre-populates the patient registration form at OPD, eliminating re-entry |
| FR-RCV-04 | On patient arrival, counter or nursing staff marks "Patient Arrived" in the system — this triggers a notification (in-app) to the referring staff member |
| FR-RCV-05 | Treating specialist records: Confirmed Diagnosis, Treatment Summary, and Outcome (Treated and Discharged / Admitted / Referred Further / Deceased) |

### 9.8 Facility Registry and Data Management

| ID | Requirement |
|----|-------------|
| FR-FAC-01 | The system shall maintain a Facility Registry containing: Facility ID, Name, Tier, District, Mandal, Address, GPS Coordinates, Contact Number, Emergency Contact, Total Bed Count, and Is Active flag |
| FR-FAC-02 | **Manual Entry:** An authorized Facility Data Administrator can update, through the web interface: Available Beds, Occupied Beds (system calculates Available Beds), and the active/inactive status of each specialty or diagnostic service |
| FR-FAC-03 | **Bulk Data Migration / Import:** The system shall provide an import function accepting structured data files (Excel / CSV) to load or update the facility master data — facility names, tiers, addresses, specialties, bed counts, and coordinates — at onboarding or when a structured data source becomes available |
| FR-FAC-04 | The import function shall include a validation step that flags rows with missing mandatory fields or unrecognized facility tiers before committing the data |
| FR-FAC-05 | Facility Data Administrators shall update bed availability at least twice daily (morning and evening); the system shall display a warning on the Facility Finder if a facility's bed data has not been refreshed in more than 12 hours |
| FR-FAC-06 | A specialty or service can be temporarily marked "Unavailable" by a Facility Data Administrator, with a reason (e.g., specialist on leave, equipment under maintenance) and an expected restoration date |
| FR-FAC-07 | State Admin users can add new facilities, edit facility details, and activate or deactivate facilities from the registry |
| FR-FAC-08 | All changes to facility data — manual or imported — are logged with the editor's user ID and timestamp for audit purposes |

### 9.9 Ambulance / Transport Coordination

| ID | Requirement |
|----|-------------|
| FR-AMB-01 | For Emergency referrals, the referral screen shall include a "Request 108 Ambulance" button |
| FR-AMB-02 | Pressing the button submits a dispatch request to the 108 service (GVK EMRI) via API, passing: patient's current facility address (pickup point), destination facility address, patient name, and Referral ID |
| FR-AMB-03 | Ambulance dispatch status (Requested / Dispatched / En Route / Arrived) is displayed within the referral tracking view |
| FR-AMB-04 | If the 108 API is unavailable, the system displays the 108 helpline number prominently for manual dispatch |

### 9.10 eSanjeevani Teleconsultation Integration

| ID | Requirement |
|----|-------------|
| FR-ESJ-01 | Prior to creating a physical referral, the system offers the referring doctor an option: "Consult a specialist via teleconsultation first?" |
| FR-ESJ-02 | If selected, an eSanjeevani session is launched between the referring doctor and an available specialist |
| FR-ESJ-03 | If the teleconsult concludes that a physical referral is needed, the doctor selects "Convert to Referral" — teleconsult notes pre-populate the referral form |
| FR-ESJ-04 | If the teleconsult resolves the case without a physical referral, the doctor closes the encounter with outcome notes; this is logged in the system for reporting |

### 9.11 Analytics and Reporting

| ID | Requirement |
|----|-------------|
| FR-RPT-01 | **Doctor / Staff View:** Personal referral history showing status, outcome, and time-to-acknowledgement for each referral they created |
| FR-RPT-02 | **DHO View:** District-level dashboard — referrals by facility, by specialty, by condition category, urgency distribution, acceptance/deferral/redirect rates, filterable by date range |
| FR-RPT-03 | **State View:** State-wide referral volumes by district and tier, inter-tier referral flow, top 10 conditions driving referrals, facilities with stale bed data |
| FR-RPT-04 | Outcome summary across referrals: % Discharged, % Admitted, % Referred Further, % Deceased |
| FR-RPT-05 | Average time metrics: referral submission to facility acknowledgement; referral submission to patient arrival |
| FR-RPT-06 | All reports exportable as PDF and Excel |

---

## 10. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| **Platform** | Responsive web application; no native mobile app in Phase 1; must be fully functional on Chrome/Firefox on Android phones and desktop browsers |
| **Performance** | Page load under 3 seconds on a 4G connection; Facility Finder results returned within 3 seconds; referral submission confirmed within 5 seconds |
| **Availability** | 99.5% uptime; planned maintenance only during 12 AM – 4 AM |
| **Scalability** | Must support concurrent users from 2,600+ PHCs and 700+ CHCs across 33 districts |
| **Low-Connectivity / Offline** | Referral forms must be composable when offline using browser-based storage; queued for submission when connection is restored; Referral ID generated client-side to avoid blocking the workflow |
| **Security** | Patient data encrypted at rest (AES-256) and in transit (TLS 1.2+); no PII in URLs or server logs; OTP rate-limited |
| **Language** | UI available in Telugu and English with a language toggle; patient SMS always includes both languages in one message |
| **Accessibility** | Compliant with GIGW v2.0; large touch targets (minimum 44×44 px); high-contrast mode; works on 360 px minimum screen width |
| **Audit Trail** | All user actions logged with timestamp, user ID, role, and IP — login, referral create/update, bed data changes, SMS triggers, imports |
| **Data Retention** | Patient and referral records retained for a minimum of 10 years per MoHFW guidelines |
| **Interoperability** | FHIR R4-compliant API layer for future ABDM integration |
| **Browser Support** | Chrome 90+, Firefox 88+, Samsung Internet 14+, Safari 14+ |

---

## 11. User Roles and Personas

### Roles and Permissions Summary

| Role | Can Do |
|------|--------|
| **ANM / ASHA / Paramedic** | Use Facility Finder; initiate basic referral; view own referrals |
| **Medical Officer (PHC/CHC Doctor)** | Full referral creation; Facility Finder; trigger patient SMS; view referral outcomes |
| **Receiving Specialist** | View incoming referrals; mark patient arrived; record outcome |
| **Counter / Front Desk Staff** | Look up referral by ID for patient registration |
| **Facility Data Administrator** | Update bed availability; manage service status; perform data import |
| **Medical Superintendent** | Accept / defer / redirect referrals; view facility dashboard |
| **District Health Officer (DHO)** | View district analytics; receive escalation alerts |
| **State Admin / System Admin** | Full access; manage users; manage facility registry; manage condition-specialty mapping |

---

### Persona 1: Dr. Ramesh — PHC Medical Officer, Nalgonda District
- MBBS; comfortable with smartphones; internet at the facility is 2G/3G and intermittent
- Sees 40–60 patients/day and refers 3–5 cases daily
- Currently: writes a referral slip, tells the patient to go to the district hospital, and never hears back
- With DHRS: opens browser, searches condition, sees the top 3 nearby facilities with the right specialist, picks one, fills a short referral form, triggers SMS to patient's family phone, and can check later if the patient arrived

### Persona 2: Lakshmi — ANM, Sub-Center, Vikarabad Mandal
- No MBBS; functional literacy in Telugu; uses a basic Android phone
- Encounters a patient in the village she cannot handle; needs guidance on where to send them
- With DHRS: logs in with mobile + OTP, uses the Facility Finder to identify the right PHC or CHC for the patient's symptoms, and either creates a referral herself or escalates to the PHC Medical Officer

### Persona 3: Dr. Sunitha — OBG Specialist, CHC Tandur
- Receives referred obstetric cases; currently these arrive without any notice
- With DHRS: checks the incoming referrals dashboard at the start of her shift; sees which high-risk pregnancies are expected today; marks arrivals; records delivery outcomes

### Persona 4: Mohammed — Facility Data Administrator, District Hospital Warangal
- Administrative staff (not a clinician)
- Logs in twice daily; updates bed counts on the ward summary screen; marks the Cardiology specialist as unavailable for 2 days while he is at a conference
- During onboarding: uploads the facility's service list via Excel import

### Persona 5: District Health Officer, Rangareddy District
- Reviews referral patterns monthly; currently has no data source
- With DHRS: opens the DHO dashboard to see which facilities in the district are generating the most referrals, what conditions are being referred most, and which receiving facilities are deferring the most cases

---

## 12. Key Workflows

### Workflow 1: Facility Finder (Without Formal Referral)

```
Scenario: ANM at Sub-Center wants to know where to direct a patient; no system referral required yet

1. ANM logs into DHRS (mobile number + OTP)
2. Goes to "Find a Facility"
3. Selects patient's condition / symptom category (e.g., "High-risk pregnancy")
4. System shows ranked list of nearby CHCs / District Hospitals with OBG capability
5. ANM notes the top result and advises the patient verbally
   OR calls the PHC Medical Officer who creates a formal referral (Workflow 2)
```

### Workflow 2: Routine Referral with Patient SMS

```
Scenario: PHC Medical Officer refers a patient to a CHC for specialist consultation

1. Doctor logs into DHRS (mobile number + OTP)
2. Searches for or registers the patient
3. Opens Facility Finder — enters "Orthopaedics" or "fracture"
4. Reviews top 3 recommended facilities (distance, bed availability, specialty active)
5. Selects a facility → clicks "Create Referral"
6. Form pre-fills with facility details; doctor adds clinical findings, ICD-10 diagnosis, urgency = Routine
7. Submits referral → Referral ID generated; receiving facility notified (dashboard + SMS)
8. Doctor clicks "Send SMS to Patient"; confirms mobile number; clicks Send
9. Patient/family receives bilingual SMS with Referral ID, hospital address, department
10. Patient travels to facility; shows Referral ID or tells it to counter staff
11. Counter staff retrieves referral record by ID → patient registered without re-entry
12. Specialist treats patient; records outcome in DHRS
13. Referring doctor sees outcome in their referral history
```

### Workflow 3: Emergency Referral with 108 Ambulance

```
Scenario: PHC doctor encounters a road accident trauma patient needing surgery

1. Doctor logs into DHRS; creates patient record
2. Uses Facility Finder — selects "Trauma / Major Injury"
3. System shows nearest facility with Surgery and emergency beds available
4. Creates referral with urgency = Emergency
5. System sends:
   ├── Dashboard alert to receiving facility (high priority)
   ├── SMS to receiving facility's emergency contact
   └── Automated voice call to receiving facility emergency number
6. Doctor clicks "Request 108 Ambulance" → dispatch request sent to GVK EMRI API
7. Ambulance dispatch status appears in referral tracking view
8. Doctor triggers SMS to patient's family with facility details
9. Patient transported; receiving team pre-alerted and prepared
```

### Workflow 4: Teleconsult Before Referral

```
Scenario: PHC doctor unsure if a skin condition needs specialist referral

1. Doctor opens patient record in DHRS
2. Clicks "Consult Specialist First (Teleconsult)"
3. eSanjeevani session opens with available Dermatologist

4a. Dermatologist resolves case remotely → Doctor closes with notes; no referral created
4b. Dermatologist advises biopsy needed → Doctor clicks "Convert to Referral"
    → Teleconsult notes pre-fill the referral form
    → Workflow 2 continues from step 6
```

### Workflow 5: Facility Data Update (Facility Data Administrator)

```
Scenario: District Hospital Warangal — morning bed update

1. Facility Data Admin logs in (mobile + OTP)
2. Navigates to "Update Facility Status"
3. Enters: Total Beds = 480, Currently Occupied = 412 → System shows Available = 68
4. Reviews specialty list; marks "Cardiology" as Unavailable — Reason: specialist on leave
   Sets expected restoration date: 2026-07-02
5. Saves → timestamp recorded; Facility Finder now reflects updated data
6. If no update by evening, DHO receives stale-data alert

--- Initial Setup / Data Migration (One-Time at Onboarding) ---
1. Facility Data Admin or State Admin goes to "Import Facility Data"
2. Downloads the provided Excel template
3. Fills in: Facility Name, Tier, District, Mandal, Address, Specialties, Bed Count, Contact
4. Uploads the file → system validates rows, flags errors
5. Admin reviews flagged rows, corrects, re-uploads if needed
6. Confirms import → facility data loaded into the registry
```

---

## 13. Data Requirements

### Core Data Entities

| Entity | Key Attributes |
|--------|---------------|
| **Patient** | Patient ID, Name, DOB, Sex, Village, Mandal, District, Mobile (primary), Aadhaar (optional, masked), ABHA ID (optional) |
| **Referral** | Referral ID, Created At, Referring Facility ID, Referring User ID, Receiving Facility ID, Urgency Level, Chief Complaint, ICD-10 Code, Clinical Notes, Status, PDF Path, Attachment Paths |
| **Referral Status Log** | Log ID, Referral ID, Status (Created / Acknowledged / Patient Arrived / Outcome Recorded), Changed By, Changed At |
| **Facility** | Facility ID, Name, Tier, District, Mandal, Address, GPS Latitude, GPS Longitude, Contact Number, Emergency Contact, Total Beds, Is Active |
| **Facility Availability** | Record ID, Facility ID, Available Beds, Occupied Beds, Updated By (User ID), Updated At |
| **Facility Specialty** | Record ID, Facility ID, Specialty ID, Is Active, Unavailable Reason, Expected Restoration Date |
| **Specialty** | Specialty ID, Specialty Name |
| **Condition–Specialty Map** | Map ID, Condition Label, ICD-10 Range or Symptom Tag, Required Specialty ID, Priority Order |
| **Referral Outcome** | Outcome ID, Referral ID, Confirmed Diagnosis, Treatment Summary, Outcome Type (Discharged / Admitted / Referred Further / Deceased), Recorded By, Recorded At |
| **User** | User ID, Name, Mobile Number (hashed for lookup), Role, Facility ID, Is Active, Created By (Admin User ID), Created At |
| **SMS Log** | Log ID, Referral ID, Triggered By (User ID), Recipient Number (masked), Message Text, Status (Sent / Failed), Sent At |
| **Import Log** | Log ID, Import Type (Facility / Specialty / ConditionMap), File Name, Imported By, Imported At, Row Count, Error Count |
| **Ambulance Request** | Request ID, Referral ID, Status, Requested At, Dispatched At, Arrived At |

### Condition–Specialty Mapping (Indicative)

| Condition / Symptom Category | Required Specialty |
|-----------------------------|--------------------|
| High-risk pregnancy, obstetric emergency | OBG |
| Chest pain, breathlessness, palpitations | General Medicine / Cardiology |
| Trauma, fractures, road accident injuries | Orthopaedics / Surgery |
| Neonatal distress, low birth weight, jaundice | Pediatrics / NICU |
| Convulsions, altered consciousness, stroke symptoms | Neurology / General Medicine |
| Eye complaints, vision loss, injury | Ophthalmology |
| Skin disorders, chronic wounds | Dermatology |
| Mental health crisis, psychiatric emergency | Psychiatry |
| Kidney disease, suspected dialysis need | Nephrology |
| Burns, significant | Surgery / Burns Unit |
| Ear, nose, throat conditions | ENT |
| Dental and oral conditions | Dental / Oral Surgery |
| Cancer screening, suspected malignancy | Oncology |

---

## 14. Integration Requirements

| System | Type | Purpose | Phase |
|--------|------|---------|-------|
| **SMS Gateway** (NIC-approved or TRAI-registered, e.g., BSNL/MSG91) | REST API | Deliver bilingual patient SMS and facility/DHO alert messages | Phase 1 |
| **108 Ambulance Service (GVK EMRI)** | REST API | Submit emergency ambulance dispatch requests | Phase 1 |
| **eSanjeevani** | API / Deep link | Launch teleconsultation; receive session outcome | Phase 1 |
| **NIC MeghRaj Cloud** | Infrastructure | Government cloud hosting for application and database | Phase 1 |
| **ABHA / ABDM** | REST API | Patient identity lookup via ABHA ID; health record linkage | Phase 2 |
| **Aadhaar eKYC (UIDAI)** | API | Alternative staff authentication | Phase 2 |
| **Government Employee ID System** | API | Alternative staff authentication | Phase 2 |

> There is no integration with an external HMIS or bed database in Phase 1. All facility capacity data is entered and managed manually within DHRS, with the option to bulk-import from structured files.

---

## 15. Compliance and Regulatory Requirements

| Area | Applicable Standard / Regulation |
|------|----------------------------------|
| Patient data privacy | Digital Personal Data Protection Act, 2023 (DPDPA) |
| Health data management policy | ABDM Health Data Management Policy (NHA) |
| Future interoperability | FHIR R4, HL7 messaging standards |
| Government web accessibility | GIGW (Guidelines for Indian Government Websites) v2.0 |
| Cloud and hosting | NIC MeghRaj (mandatory for Government health data) |
| Records retention | MoHFW Health Records guidelines (minimum 10 years) |
| Language requirements | Official Languages Act — Telugu as primary regional language |
| SMS / OTP regulations | TRAI Telecom Commercial Communications Customer Preference Regulations; DLT registration required for all transactional SMS sender IDs |
| Aadhaar data handling | Aadhaar Act, 2016 — Aadhaar number stored only in masked/tokenized form |

---

## 16. Assumptions and Constraints

### Assumptions

- Government health facilities at PHC level and above have at least intermittent internet access (2G/3G or Wi-Fi)
- Sub-centers with no direct internet will access DHRS via the PHC — ANMs may use the PHC doctor's device or a shared facility tablet
- Facility Data Administrators at each hospital are identified, designated, and trained during onboarding
- They commit to updating bed availability at least twice daily
- 108 Ambulance Service (GVK EMRI) can provide a REST API, or will agree to develop one for this integration
- ASHA workers and patients/families can receive SMS on a basic mobile (feature phone or smartphone)
- A structured data source (even Excel) exists at the state or district level for initial facility master data — if not, data will be collected during onboarding field visits

### Constraints

- **No automated bed data feed:** Facility bed counts and service availability are manually maintained by designated staff — the system's recommendation quality depends on the discipline of these updates
- **Phase 1 authentication is mobile number + OTP only** — Employee ID and Aadhaar eKYC are deferred to Phase 2
- **No patient-facing access** — all system access is for healthcare staff; patients interact via SMS only
- **Connectivity in remote/tribal areas** — tribal districts (Adilabad, Kumuram Bheem, Bhadradri Kothagudem) may have very limited connectivity; offline capability is essential
- **Staff digital literacy varies** — the UI must require minimal training; minimal free-text input; preference for dropdowns and selections
- **Language** — Telugu is primary; English is secondary; Urdu support is a future consideration for some districts
- Budget and procurement timelines to be confirmed by the State Health Department

---

## 17. Success Metrics / KPIs

| KPI | Current Baseline | Target — End of Year 1 | Target — End of Year 2 |
|-----|-----------------|------------------------|------------------------|
| % of inter-facility referrals made digitally | ~0% | 60% | 90% |
| Average time to create a referral | 15–20 min (paper) | Under 5 min | Under 3 min |
| % of referrals where patient SMS was triggered by staff | ~0% | 80% | 95% |
| % of referrals acknowledged by receiving facility | ~0% | 75% | 95% |
| % of referrals with patient arrival confirmed | ~0% | 50% | 75% |
| % of referrals with clinical outcome recorded | ~0% | 40% | 70% |
| Wrong-facility rate (patient turned away at receiving facility) | Est. 15–20% | Under 10% | Under 5% |
| % of facilities with bed data updated within last 12 hours | 0% | 60% | 85% |
| Emergency referral acknowledgement time | Unknown | Under 10 min | Under 5 min |

---

## 18. Out of Scope

The following are explicitly **not in scope** for Phase 1:

| Item | Note |
|------|------|
| Private hospital integration | Government facilities only |
| Patient-facing web portal or mobile app | Patients interact via SMS only |
| Insurance / Aarogyasri / PMJAY billing and claims | Separate system |
| Full Electronic Health Records (EHR) | DHRS records referral-specific clinical notes only |
| Telemedicine platform (eSanjeevani itself) | Integrated via API; not rebuilt |
| Pharmacy, medicine inventory, supply chain | Out of scope |
| Staff payroll or HR management | Out of scope |
| Employee ID + OTP and Aadhaar eKYC authentication | Deferred to Phase 2 |
| ABHA / ABDM patient identity integration | Deferred to Phase 2 |
| Integration with any external HMIS bed database | No such system exists currently |
| Inter-state referrals | Out of scope for Phase 1 |

---

## 19. Open Questions

| # | Question | Owner | Status |
|---|----------|-------|--------|
| Q1 | Which 2–3 districts are selected for the pilot? Suggested: Nalgonda (large rural PHC network) + Vikarabad (tribal + rural mix) | Program Management | Open |
| Q2 | Is there any existing Excel or structured dataset of Telangana government facilities with specialties and coordinates that can be used for initial data migration? | Director of Health / NIC | Open |
| Q3 | What is GVK EMRI's API readiness and SLA for 108 integration? | GVK EMRI | Open |
| Q4 | Should ITDA (Integrated Tribal Development Agency) hospitals in scheduled tribal areas be included in the facility registry from the start? | Tribal Welfare Dept | Open |
| Q5 | Who maintains the condition-to-specialty mapping table post go-live — a central clinical committee or individual DHOs? | Health Dept | Open |
| Q6 | Should state-level teaching hospitals (Gandhi, NIMS, Niloufer) have a central referral queue managed by their own admin, or do referrals go directly to specialty departments? | Teaching Hospital Admin | Open |
| Q7 | What is the approved NIC MeghRaj environment (shared vs. dedicated) and data classification level applicable for patient health data in this system? | NIC / IT Dept | Open |
| Q8 | Is Urdu language support required at launch for districts with significant Urdu-speaking populations (Hyderabad, Nizamabad)? | Health Dept | Open |

---

## 20. Appendices

### Appendix A: Referral Urgency Classification

| Level | Definition | System Response |
|-------|-----------|-----------------|
| **Routine** | Non-emergency; specialist consultation needed within days | Dashboard notification + SMS to receiving facility |
| **Urgent** | Condition deteriorating; specialist needed within 24 hours | Dashboard + SMS; escalation to DHO if unacknowledged within 1 hour |
| **Emergency** | Life-threatening; immediate intervention required | Dashboard alert + SMS + automated voice call; 108 ambulance request; escalation to DHO within 15 minutes if unacknowledged |

---

### Appendix B: Phase Roadmap

| Phase | Timeline (Indicative) | Scope |
|-------|-----------------------|-------|
| **Phase 1** | Months 1–12 | Web app for healthcare staff; mobile + OTP login; manual bed/service updates; bulk facility data import; staff-triggered patient SMS; 108 and eSanjeevani integration; pilot in 2–3 districts |
| **Phase 2** | Months 12–24 | Employee ID + OTP and Aadhaar eKYC authentication; ABHA patient identity integration; state-wide rollout; enhanced analytics and forecasting |
| **Phase 3** | Post Year 2 | Full ABDM / FHIR integration; automated bed data feed if HMIS developed; inter-state referral support; potential patient-facing status portal |

---

### Appendix C: Telangana District Reference

The system must cover all **33 districts** of Telangana. Priority districts for pilot and early rollout:

- **North (Tribal):** Adilabad, Kumuram Bheem Asifabad, Mancherial, Nirmal
- **East:** Nalgonda, Suryapet, Khammam, Bhadradri Kothagudem
- **South:** Mahabubnagar, Nagarkurnool, Wanaparthy, Gadwal, Narayanpet
- **Central / West:** Vikarabad, Sangareddy, Medak, Siddipet, Jangaon

---

*End of Document*

---

*This document is a draft for review by the Department of Health, Medical and Family Welfare, Government of Telangana. All figures and statistics are indicative and should be validated against current government data sources before implementation.*
