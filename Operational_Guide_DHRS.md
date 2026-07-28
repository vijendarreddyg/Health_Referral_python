# Operational Guide
## Digital Hospital Referral System (DHRS)
### System Administration and IT Operations
#### Department of Health, Medical and Family Welfare, Telangana / NIC Telangana

---

**Document Version:** 1.0
**Date:** June 30, 2026
**Audience:** System Administrators, District Administrators, NIC Engineers, IT Support Staff
**Classification:** Internal — IT Operations

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [System Architecture Reference](#2-system-architecture-reference)
3. [Daily Operational Tasks](#3-daily-operational-tasks)
4. [User Account Management](#4-user-account-management)
5. [Facility Registry Management](#5-facility-registry-management)
6. [Condition-to-Specialty Mapping Management](#6-condition-to-specialty-mapping-management)
7. [SMS Gateway Operations](#7-sms-gateway-operations)
8. [Integration Management](#8-integration-management)
9. [Backup and Recovery Operations](#9-backup-and-recovery-operations)
10. [Monitoring and Log Management](#10-monitoring-and-log-management)
11. [Audit and Compliance Operations](#11-audit-and-compliance-operations)
12. [Common Issues and Troubleshooting](#12-common-issues-and-troubleshooting)
13. [Escalation and Support Matrix](#13-escalation-and-support-matrix)
14. [Scheduled Maintenance Procedures](#14-scheduled-maintenance-procedures)
15. [Security Operations](#15-security-operations)
16. [Capacity Planning](#16-capacity-planning)
17. [Appendix: Key Configuration Reference](#17-appendix-key-configuration-reference)
18. [Appendix: Health Check and Smoke Test Scripts](#18-appendix-health-check-and-smoke-test-scripts)

---

## 1. Introduction

This Operational Guide is for **System Administrators, District Administrators, NIC Engineers, and IT support staff** responsible for operating and maintaining the Digital Hospital Referral System (DHRS) post go-live.

This guide covers day-to-day administration, user and facility management, integration health monitoring, backup and recovery, troubleshooting, and security operations.

**For deployment and release procedures**, refer to the Deployment and Release Document.
**For user-facing instructions**, refer to the User Manual.

### 1.1 Administrator Roles in DHRS

| Role | Scope | Key Responsibilities |
|------|-------|---------------------|
| **State Admin / System Admin** | State-wide | User management; facility registry; condition-specialty mapping; state analytics; system configuration |
| **District Admin** | One district | User management within district; facility data oversight; DHO support |
| **NIC Engineer** | Infrastructure | Server operations; deployment; backup; monitoring; network |
| **IT Helpdesk** | All users | First-line user support; password/OTP issues; device and browser support |

### 1.2 Admin Access

All admin access is via the DHRS web interface. NIC Engineers additionally require:
- SSH access via NIC VPN for server-level operations
- Database access via NIC VPN + DB admin credentials (stored in secrets vault)
- Container registry access for image pulls

No admin role provides direct database write access outside of the DHRS application layer, except NIC Engineers performing approved maintenance.

---

## 2. System Architecture Reference

### 2.1 Component Summary

| Component | Technology | Location |
|-----------|------------|----------|
| Web Application | Containerized (Docker) | NIC MeghRaj App Servers (2 instances) |
| Database | PostgreSQL 14+ (encrypted AES-256) | NIC MeghRaj DB Server (primary + replica) |
| Object Storage | NIC-managed bucket | NIC MeghRaj |
| Load Balancer | NIC-managed | NIC MeghRaj |
| SMS Gateway | REST API (DLT-registered provider) | External (BSNL / MSG91 or equivalent) |
| 108 API | REST API (GVK EMRI) | External |
| eSanjeevani | REST API / deep link | External (NHA/MoHFW) |
| Monitoring | NIC-approved tool (Prometheus + Grafana or equivalent) | NIC MeghRaj |

### 2.2 Key URLs and Endpoints (Production)

| Endpoint | URL | Notes |
|----------|-----|-------|
| Application (public) | https://dhrs.telangana.gov.in [TBD] | HTTPS only; HTTP redirects to HTTPS |
| Health check | https://dhrs.telangana.gov.in/health | Returns `{"status":"ok"}` when healthy |
| Admin panel | https://dhrs.telangana.gov.in/admin | State Admin only; requires login |
| Monitoring dashboard | [NIC Grafana URL — TBD] | NIC VPN required |
| Database (internal) | db.dhrs.internal:5432 | NIC VPN + DB credentials required |

### 2.3 Network Topology

```
Internet users (healthcare staff)
         │ HTTPS (TLS 1.2+)
         ▼
   NIC WAF / DDoS Shield
         │
   NIC Load Balancer
    ┌────┴────┐
  App-1     App-2      ← Docker containers; rolling restarts
    └────┬────┘
         │ Internal TLS
    DB Primary  ──── DB Replica
         │
   Object Storage (attachments, PDFs, import logs)
```

---

## 3. Daily Operational Tasks

### 3.1 Morning Health Check (Every Day — NIC Engineer or IT Lead)

Perform the following checks each morning before 9:00 AM IST:

| Check | How | Expected |
|-------|-----|----------|
| Application is reachable | Open https://dhrs.telangana.gov.in in browser | Login page loads in < 3 seconds |
| Health endpoint | `curl -s https://dhrs.telangana.gov.in/health` | `{"status":"ok"}` |
| Both app containers are running | `docker ps` on both app servers (via VPN) | `dhrs_app_1` and `dhrs_app_2` in `Up` state |
| Database primary is healthy | Check DB monitoring dashboard | Connections active; replication lag < 10 seconds |
| Error rate overnight | Check monitoring dashboard (HTTP 5xx) | < 1% of requests |
| Disk usage | Check monitoring dashboard | < 70% on all servers |
| SMS gateway | Check gateway dashboard or last 24h delivery report | Delivery rate > 95% |
| Overnight backup completed | Check backup storage for today's snapshot | Snapshot present; size > 0 |

**If any check fails:** Follow the troubleshooting steps in Section 12 or escalate per Section 13.

Record the daily check result in the Operations Log (shared spreadsheet or ticket system).

---

### 3.2 Stale Bed Data Review (Every Morning — District Admin)

1. Log in to DHRS Admin
2. Navigate to **Facility Registry → Bed Data Status**
3. The system flags any facility whose bed data has not been updated in the last 12 hours
4. Contact the Facility Data Administrator at flagged facilities to prompt an update
5. Persistent non-updaters should be escalated to the District Health Officer

---

### 3.3 Weekly Operational Review

| Task | Frequency | Owner |
|------|-----------|-------|
| Review error logs for patterns | Weekly | NIC Engineer |
| Review SMS delivery success rate | Weekly | IT Lead |
| Review disk and memory trends — assess if scaling is needed | Weekly | NIC Engineer |
| Review open defect/support tickets | Weekly | IT Lead |
| Verify DB replica lag is within acceptable bounds | Weekly | NIC Engineer |
| Review user login activity — flag inactive or suspicious accounts | Weekly | State Admin |
| Check that all pilot district facilities have at least 1 active Facility Data Admin | Weekly | District Admin |

---

## 4. User Account Management

### 4.1 Creating a New User Account

Only **System Admins and District Admins** can create user accounts. Users cannot self-register.

**Steps (via Admin UI):**

1. Log in as System Admin or District Admin
2. Navigate to **Admin → User Management → Add User**
3. Fill in:
   - Full Name
   - Mobile Number (this is the login credential — must be the user's registered work mobile)
   - Role (see role list below)
   - Assigned Facility (select from the facility registry)
4. Tap **"Create User"**
5. The user can now log in with their mobile number + OTP

**Available roles:**

| Role | What to Select |
|------|---------------|
| ANM / ASHA Worker | `anm_asha` |
| Medical Officer (PHC/CHC Doctor) | `medical_officer` |
| Receiving Specialist | `specialist` |
| Counter / Front Desk Staff | `counter_staff` |
| Facility Data Administrator | `facility_data_admin` |
| Medical Superintendent | `medical_superintendent` |
| District Health Officer | `district_health_officer` |
| District Admin | `district_admin` |
| State Admin / System Admin | `state_admin` |

> **Important:** Assign the minimum role required. Do not assign `state_admin` unless the user genuinely needs state-wide access.

---

### 4.2 Editing a User Account

1. Navigate to **Admin → User Management**
2. Search for the user by name or mobile number
3. Tap **"Edit"**
4. You can update: Name, Role, Assigned Facility, Active status
5. **You cannot change the mobile number** — if a user's mobile number changes, deactivate the old account and create a new one with the new number

---

### 4.3 Deactivating a User Account

Deactivate (do not delete) an account when a staff member leaves or transfers:

1. Find the user in User Management
2. Toggle **"Active"** to Off (or tap "Deactivate")
3. The user's historical referrals and actions remain visible in the system
4. The user can no longer log in

> **Never delete user accounts.** Deletion would break the audit trail. Always deactivate.

---

### 4.4 Bulk User Creation

For onboarding a new district with many staff members:

1. Navigate to **Admin → User Management → Bulk Import Users**
2. Download the user import template (Excel)
3. Template columns: Full Name, Mobile Number, Role, Facility Code
4. Upload the completed template
5. Review the validation summary (errors flagged for missing fields, invalid roles, unrecognized facility codes)
6. Confirm import

---

### 4.5 User Cannot Log In — Troubleshooting

| Symptom | Likely Cause | Resolution |
|---------|-------------|------------|
| "Mobile number is not registered" | Account not created | Create the account in User Management |
| OTP not received | Wrong mobile number entered; gateway delay | Confirm mobile number is correct; wait 2 minutes; retry |
| OTP expired | Waited more than 5 minutes | Request a new OTP |
| "Too many OTP requests" | Rate limit hit (3 per hour) | Wait 1 hour; or check if someone else is using the same number |
| "Access Denied" on a page | Role mismatch | Check the user's assigned role in User Management |
| Session expires very quickly | Browser is blocking cookies | Instruct user to allow cookies for the DHRS domain |
| Account inactive | Account was deactivated | Reactivate in User Management if appropriate |

---

### 4.6 OTP Issues — Admin Override

There is no admin override for OTP delivery — this is by design for security. If a user cannot receive OTP:

1. Confirm the mobile number in their account is correct
2. Confirm the user has network connectivity and SMS reception
3. Check the SMS gateway delivery log for that number
4. If the mobile number needs to be changed (staff's number changed), deactivate the old account and create a new one

---

## 5. Facility Registry Management

### 5.1 Viewing the Facility Registry

1. Navigate to **Admin → Facility Registry**
2. The full list of government facilities is displayed with: Name, Tier, District, Mandal, Active status, Bed count, Last bed update time

---

### 5.2 Adding a New Facility

1. Navigate to **Admin → Facility Registry → Add Facility**
2. Fill in all required fields:

| Field | Required | Notes |
|-------|----------|-------|
| Facility Name | Yes | Full official name |
| Tier (Level 1–6) | Yes | Sub-Center, PHC, CHC, Area Hospital, District Hospital, Teaching Hospital |
| District | Yes | Select from Telangana's 33 districts |
| Mandal | Yes | Select from mandals within the district |
| Address | Yes | Full postal address |
| GPS Latitude | Yes | Decimal degrees (e.g., 17.3850) |
| GPS Longitude | Yes | Decimal degrees (e.g., 78.4867) |
| Contact Number | Yes | Main facility phone |
| Emergency Contact | Yes (for Level 3+) | Emergency/duty doctor contact for Emergency referral voice calls |
| Total Bed Count | Yes | Total beds (initial count) |
| Is Active | Yes | Set to Active to make visible in Facility Finder |

3. After saving the facility, add its **specialties and services** via the Specialty tab on the facility record

---

### 5.3 Editing Facility Details

1. Find the facility in the registry; tap **"Edit"**
2. Update the relevant fields
3. All changes are logged with your user ID and timestamp (audit trail)

> **GPS coordinates are critical.** Distance-based ranking in the Facility Finder depends on accurate GPS coordinates. Verify coordinates against Google Maps or a GPS device for any new facility.

---

### 5.4 Activating and Deactivating Facilities

- **Deactivate** a facility when it is temporarily or permanently closed: set "Is Active" = Off
- Deactivated facilities do not appear in Facility Finder results
- **Do not delete** facility records — they are linked to historical referrals

---

### 5.5 Bulk Facility Import

For initial onboarding of a district's facilities, use the bulk import function:

1. Navigate to **Admin → Facility Registry → Import Facilities**
2. Download the Excel template
3. Required columns: Facility Name, Tier, District, Mandal, Address, GPS Lat, GPS Long, Specialties (semicolon-separated), Bed Count, Contact Number, Emergency Contact
4. Upload; review validation summary; correct errors; confirm import
5. After import, each imported facility should be reviewed to confirm GPS accuracy and specialty list completeness

**Common import errors:**

| Error | Fix |
|-------|-----|
| "Missing mandatory field: District" | Ensure every row has a district value matching Telangana's 33 district names exactly |
| "Unrecognized Tier value" | Only accepted values: `Sub-Center`, `PHC`, `CHC`, `Area Hospital`, `District Hospital`, `Teaching Hospital` |
| "Invalid GPS format" | GPS must be decimal degrees, not degrees/minutes/seconds (convert if needed) |
| "Duplicate facility name in district" | Two rows have the same name and district — review and remove duplicates |

---

### 5.6 Managing Facility Specialties

For each facility, the list of active specialties determines what referrals can be routed to it.

To add or modify specialties for a facility:
1. Open the facility record; tap **"Specialties"** tab
2. Select specialties from the master list (maintained in Section 6)
3. Mark each specialty as **Active** or **Inactive**
4. For inactive specialties, a reason and expected restoration date should be noted by the Facility Data Admin (they do this from their role; you can override from the admin panel)

**Master specialty list (configurable by State Admin):**

| Specialty | Code |
|-----------|------|
| General Medicine | GEN_MED |
| Obstetrics & Gynaecology (OBG) | OBG |
| Paediatrics | PAED |
| Surgery (General) | SURG |
| Orthopaedics | ORTHO |
| Cardiology | CARDIO |
| Neurology | NEURO |
| Ophthalmology | OPHTHAL |
| ENT | ENT |
| Dermatology | DERM |
| Psychiatry | PSYCH |
| Nephrology | NEPHRO |
| Oncology | ONCO |
| Burns Unit | BURNS |
| NICU | NICU |
| ICU | ICU |
| Dental / Oral Surgery | DENTAL |
| Radiology (X-ray) | XRAY |
| Radiology (CT/MRI) | CT_MRI |
| Pathology / Lab | LAB |
| Blood Bank | BLOOD_BANK |

To add a new specialty to the master list: navigate to **Admin → Specialty Management → Add Specialty**.

---

## 6. Condition-to-Specialty Mapping Management

The Facility Finder works by mapping a patient's condition to the required specialty. This mapping table is **configurable by State Admin without a code change or deployment**.

### 6.1 Viewing the Mapping Table

Navigate to **Admin → Condition-Specialty Mapping**

Each mapping entry has:
- **Condition Label** (what the healthcare worker sees in the search dropdown, e.g., "High-risk pregnancy")
- **ICD-10 Range or Symptom Tag** (for reference and future API linkage)
- **Required Specialty** (which specialty this condition maps to)
- **Priority Order** (if a condition maps to multiple specialties, which is the primary)

---

### 6.2 Adding a New Condition Mapping

1. Navigate to **Admin → Condition-Specialty Mapping → Add Mapping**
2. Fill in:
   - Condition Label (the search term the healthcare worker will type or select)
   - ICD-10 Code or Range (optional but recommended)
   - Required Specialty (select from master specialty list)
   - Priority (1 = primary specialty; 2 = secondary; etc.)
3. Tap **"Save"**
4. The new condition appears in the Facility Finder search dropdown immediately — no deployment required

---

### 6.3 Editing or Removing a Mapping

- To edit: open the mapping; modify; save
- To remove: deactivate the mapping (do not delete — deactivation preserves history)

> **Clinical governance:** Changes to the condition-specialty mapping should be reviewed and approved by a designated clinical committee or CMO before being saved in the system. The mapping directly affects which facilities are recommended to patients. Maintain a separate change log of who approved each mapping change and when.

---

### 6.4 Current Mapping Table (Reference)

| Condition Label | Required Specialty | Notes |
|----------------|--------------------|-------|
| High-risk pregnancy, obstetric emergency | OBG | — |
| Normal delivery support | OBG | Refers to Level 3+ |
| Neonatal distress, low birth weight, jaundice | PAED / NICU | Priority: NICU if available |
| Chest pain, breathlessness, palpitations | GEN_MED / CARDIO | Priority: CARDIO if available |
| Trauma, fractures, road accident injuries | ORTHO / SURG | — |
| Convulsions, altered consciousness, stroke | NEURO / GEN_MED | Priority: NEURO |
| Eye complaints, vision loss, injury | OPHTHAL | — |
| Skin disorders, chronic wounds | DERM | — |
| Mental health crisis, psychiatric emergency | PSYCH | — |
| Kidney disease, suspected dialysis need | NEPHRO | — |
| Burns (significant) | BURNS / SURG | Priority: BURNS |
| Ear, nose, throat conditions | ENT | — |
| Dental and oral conditions | DENTAL | — |
| Cancer screening, suspected malignancy | ONCO | — |
| Blood transfusion required | BLOOD_BANK | — |
| CT scan / MRI required | CT_MRI | — |

---

## 7. SMS Gateway Operations

### 7.1 Overview

DHRS uses a TRAI-registered SMS gateway (DLT-compliant) for four message types:
- OTP messages to healthcare staff during login
- Patient referral SMS (bilingual Telugu + English)
- Facility alert SMS (to receiving facility on new referral)
- DHO escalation SMS (for unacknowledged Emergency/Urgent referrals)

### 7.2 Checking SMS Gateway Health

**Via the DHRS Admin UI:**
1. Navigate to **Admin → System Status → SMS Gateway**
2. The panel shows: Gateway status (Connected / Disconnected), delivery rate (last 24 hours), count of sent/failed messages

**Via the gateway provider's dashboard:**
Log in to the SMS gateway provider's portal to see:
- Real-time delivery reports
- Failed message logs with error codes
- DLT template status

---

### 7.3 SMS Delivery Rate Monitoring

Expected delivery rate: **≥ 95%**

If the delivery rate drops below 95%:

| Cause | Check | Resolution |
|-------|-------|------------|
| Incorrect API key | Gateway dashboard → API logs | Update API key in secrets vault; redeploy config |
| DLT template rejection | Gateway dashboard → Template status | Contact DLT platform; re-submit template if rejected |
| Number in DND registry | Gateway delivery report shows DND | Advise staff/patient to opt out of DND for transactional SMS |
| Gateway service outage | Provider status page | Contact provider support; monitor for restoration |
| Wrong Sender ID | Gateway logs show sender ID mismatch | Verify DLT-registered Sender ID in config |

---

### 7.4 DLT Template Management

All SMS templates must be registered on the DLT platform before use. If a template is modified:

1. Submit the updated template to the DLT platform for re-approval (takes 1–3 business days typically)
2. Do not update the template content in the application until the new template is approved and the new Template ID is received
3. Update the Template ID in the application configuration (secrets vault or config)
4. Test in UAT before production

**Templates currently registered:**

| Template | DLT Template ID | Last Updated |
|----------|----------------|--------------|
| OTP | [TBD] | [TBD] |
| Patient Referral SMS (Bilingual) | [TBD] | [TBD] |
| Facility Alert SMS | [TBD] | [TBD] |
| DHO Escalation SMS | [TBD] | [TBD] |

---

### 7.5 Handling SMS Failures Reported by Users

When a healthcare staff member reports that a patient did not receive their SMS:

1. Ask for the Referral ID
2. In Admin UI, navigate to **Admin → SMS Logs**; search by Referral ID
3. Check the log entry: Status (Sent / Failed), Recipient Number (masked), Timestamp
4. If Status = **Sent**: the gateway accepted the message — it may have been filtered by the recipient's handset or DND settings
5. If Status = **Failed**: check the error code from the gateway; follow resolution steps in Section 7.3
6. Advise the healthcare worker to re-trigger the SMS from the referral page (if the gateway is now working), or note as "Verbally Communicated"

---

## 8. Integration Management

### 8.1 108 Ambulance API (GVK EMRI)

**Expected behavior:** When a Medical Officer taps "Request 108 Ambulance" for an Emergency referral, DHRS sends a REST API call to GVK EMRI with: pickup address, destination address, patient name, and Referral ID.

**Health check:**
1. Navigate to **Admin → System Status → 108 API**
2. Last API call result and response time are shown

**If 108 API is unavailable:**
- DHRS automatically displays the 108 helpline number to the healthcare worker
- Log the outage in the Operations Log
- Contact GVK EMRI technical support (see Section 13)

**Ambulance request log:**
- Navigate to **Admin → Ambulance Requests** to view all 108 dispatch records, statuses, and timestamps
- If a dispatch request shows "Requested" but never progresses to "Dispatched", contact GVK EMRI to verify their end

---

### 8.2 eSanjeevani Integration

**Expected behavior:** When a Medical Officer taps "Consult Specialist First", DHRS launches an eSanjeevani session. After the session, the outcome is communicated back to DHRS (via webhook or polling).

**Health check:**
1. Navigate to **Admin → System Status → eSanjeevani**
2. API reachability status and last session record are shown

**If eSanjeevani is unavailable:**
- The "Consult Specialist First" button will show an error
- The Medical Officer can still proceed directly to "Create Referral" — this is the expected fallback
- Log the outage; contact eSanjeevani support (see Section 13)

**Teleconsult session log:**
- Navigate to **Admin → Teleconsult Sessions** to view all eSanjeevani sessions initiated from DHRS, their outcomes, and whether they converted to a referral

---

### 8.3 Integration Status Dashboard

A summary integration health view is available to State Admin and NIC Engineers:

1. Navigate to **Admin → System Status**
2. Three panels are shown: SMS Gateway, 108 API, eSanjeevani — each showing: Connected / Disconnected, last successful call, error count in last 24 hours

Check this dashboard during the morning health check.

---

## 9. Backup and Recovery Operations

### 9.1 Backup Schedule

| Backup Type | Schedule | Retention | Storage |
|-------------|----------|-----------|---------|
| Full database snapshot | Daily at 1:00 AM IST | 90 days | NIC Backup Storage |
| Incremental DB backup | Every 6 hours | 7 days | NIC Backup Storage |
| Monthly archive | 1st of each month | 10 years | NIC Long-Term Storage (per MoHFW) |
| Object storage (attachments, PDFs) | Continuous replication | 10 years | NIC Secondary Storage |
| Audit log archive | Monthly | 10 years | NIC Long-Term Storage |

### 9.2 Verifying Backup Completion

Every morning, confirm the overnight backup completed:

```bash
# Check backup file exists and is non-empty
ls -lh /backups/dhrs_prod_$(date +%Y%m%d)*.dump

# Expected: file size > 0; timestamp matches today
```

If no backup file exists or size is 0:
1. Check the backup job logs in NIC's backup management console
2. Trigger a manual backup immediately (see Section 9.3)
3. Escalate to NIC Engineer

---

### 9.3 Manual Backup

To run an on-demand backup (before a deployment or when the scheduled backup failed):

```bash
# Run from DB server via NIC VPN
pg_dump -h <db_host> -U <db_user> -d dhrs_prod \
  -F c -f /backups/dhrs_prod_manual_$(date +%Y%m%d_%H%M%S).dump

# Verify completion
echo "Exit code: $?"
ls -lh /backups/dhrs_prod_manual_*.dump
```

---

### 9.4 Database Restore Procedure

Use this for: rollback after a failed deployment; data recovery after corruption; disaster recovery.

**Before restoring, confirm:**
- [ ] The reason for restore is understood and approved by IT Lead
- [ ] The target backup file has been identified (correct timestamp)
- [ ] Application containers are stopped (to prevent writes during restore)

```bash
# Stop application containers
docker stop dhrs_app_1 dhrs_app_2

# Drop and recreate the database (DESTRUCTIVE — requires approval)
psql -h <db_host> -U postgres -c "DROP DATABASE dhrs_prod;"
psql -h <db_host> -U postgres -c "CREATE DATABASE dhrs_prod;"

# Restore from backup
pg_restore -h <db_host> -U <db_user> -d dhrs_prod \
  /backups/dhrs_prod_<TIMESTAMP>.dump

# Verify row counts (compare against last known counts)
psql -h <db_host> -U <db_user> -d dhrs_prod \
  -c "SELECT COUNT(*) FROM referrals; SELECT COUNT(*) FROM patients; SELECT COUNT(*) FROM facilities;"

# Restart application containers
docker start dhrs_app_1 dhrs_app_2

# Run smoke tests
curl -s https://dhrs.telangana.gov.in/health
```

---

### 9.5 Quarterly Restore Test

Every quarter, test the backup restore procedure in the UAT environment to confirm backups are recoverable:

1. Take a copy of the latest production backup (anonymized/sanitized before transferring to UAT)
2. Restore to the UAT database
3. Verify the application starts and key data (facilities, referrals count) is present
4. Record the test result in the Operations Log

---

## 10. Monitoring and Log Management

### 10.1 Monitoring Dashboard Access

The monitoring dashboard (Prometheus + Grafana or NIC-provided equivalent) is accessible via NIC VPN at the URL provided by NIC IT. It requires NIC admin credentials.

**Key dashboards:**

| Dashboard | What It Shows |
|-----------|--------------|
| Application Health | HTTP request rate, error rate (5xx), response time percentiles |
| Database Health | Query times, connection count, replication lag |
| SMS Health | SMS send volume, delivery rate, failure rate by template |
| Integration Health | 108 API and eSanjeevani response rates |
| Infrastructure | CPU, memory, disk usage on all servers |
| Referral Activity | Referrals created per hour (operational view for DHOs/admins) |

---

### 10.2 Alert Thresholds and Response

| Alert | Threshold | Severity | Response |
|-------|-----------|----------|----------|
| HTTP 5xx error rate | > 1% warning; > 5% critical | P2 / P1 | Check app logs; restart containers if needed |
| Application unreachable | Health endpoint returns non-200 | P1 | Immediate — restart containers; check DB |
| Response time | p95 > 3 seconds | P2 | Check DB query performance; scale if needed |
| DB replication lag | > 30 seconds | P2 | Check DB server; contact NIC |
| Disk usage | > 70% warning; > 90% critical | P2 / P1 | Clean old logs; request storage expansion |
| SMS failure rate | > 5% warning; > 15% critical | P2 / P1 | Check SMS gateway; see Section 7.3 |
| 108 API unavailable | Consecutive failures > 5 | P2 | Check API endpoint; contact GVK EMRI |

---

### 10.3 Application Log Access

Application logs are written as structured JSON. Access via:

```bash
# SSH to app server via NIC VPN
# View live logs
docker logs dhrs_app_1 --follow

# Search for errors in the last hour
docker logs dhrs_app_1 --since 1h 2>&1 | grep '"level":"error"'

# View a specific date's log (if log rotation is configured)
cat /var/log/dhrs/app_2026-06-30.log | grep '"level":"error"'
```

**Log levels:**

| Level | When It Appears |
|-------|----------------|
| `ERROR` | Exceptions; failed API calls; DB errors — always investigate |
| `WARN` | Non-fatal issues; retried operations; configuration warnings |
| `INFO` | Normal operational events (login, referral created, SMS sent) |
| `DEBUG` | Verbose detail — disabled in production; enable temporarily for troubleshooting |

> **Do not enable DEBUG logging in production for more than 30 minutes** — it generates high log volume and may write performance-sensitive output.

---

### 10.4 Audit Log Access

The audit log records all user actions for compliance. Accessible to State Admin via the Admin UI:

1. Navigate to **Admin → Audit Log**
2. Filter by: User, Action Type, Date Range, Facility
3. Export to Excel for compliance reporting

Audit log entries include:
- Timestamp (IST)
- User ID and Role
- Action (e.g., `referral_created`, `sms_triggered`, `bed_data_updated`, `user_created`)
- Referral ID or Facility ID (if applicable)
- Client IP address
- HTTP method and path

The audit log is **read-only** in the admin UI — no entries can be edited or deleted. It is archived monthly to long-term storage.

---

### 10.5 Log Retention

| Log Type | Online Retention | Archive Retention |
|----------|-----------------|-------------------|
| Application logs | 90 days | Not archived (can be regenerated from events) |
| Access logs | 90 days | Not archived |
| Audit logs | 2 years (online) | 10 years (archived) |
| DB slow query logs | 30 days | Not archived |
| Import logs | 1 year (online) | 5 years (archived) |
| SMS logs (in DB) | Retained as part of DB | 10 years (per referral retention policy) |

---

## 11. Audit and Compliance Operations

### 11.1 Monthly Audit Log Export

At the end of each month, export the audit log for the month to the long-term archive:

1. Navigate to **Admin → Audit Log → Export**
2. Set date range to the completed month
3. Export to CSV
4. Archive the file in NIC long-term storage per the naming convention: `dhrs_audit_YYYY_MM.csv`
5. Record the export in the Operations Log

---

### 11.2 User Access Review (Quarterly)

Every quarter, review all user accounts:

1. Navigate to **Admin → User Management**
2. Export the user list
3. Share with each District Health Officer for validation:
   - Are all accounts for staff who are currently employed?
   - Are roles assigned correctly?
   - Are there accounts for staff who have transferred or resigned?
4. Deactivate any accounts flagged by DHOs
5. Record the review date and any changes in the Operations Log

---

### 11.3 Data Protection Compliance (DPDPA 2023)

Key operational obligations under the Digital Personal Data Protection Act, 2023:

| Obligation | How DHRS Handles It | Admin Action Required |
|------------|--------------------|-----------------------|
| Data minimization | Minimum patient data collected (name, age, sex, village, mobile) | No action — by design |
| Aadhaar masking | Aadhaar stored and displayed as XXXX XXXX XXXX (last 4 only) | Verify masking in any new screens added |
| No PII in logs | Application configured to suppress PII from logs | Review during each release |
| Data retention | 10 years for patient and referral records | Long-term archive configured in backup schedule |
| Access control | Role-based; no cross-facility access below DHO level | Review during quarterly user access review |
| Security incident notification | CERT-In and affected individuals within 72 hours of a breach | See Section 15.3 |

---

### 11.4 Annual Security Audit

Coordinate with NIC and the State IT Department for an annual:
- Penetration test of the DHRS web application
- Infrastructure vulnerability assessment
- Access review and privilege audit
- Review of encryption key rotation status

Findings should be triaged and resolved within the timelines specified by the State IT Security policy.

---

## 12. Common Issues and Troubleshooting

### 12.1 Application Not Loading / Login Page Blank

| Check | Command / Action |
|-------|-----------------|
| 1. Are containers running? | `docker ps` — expect `dhrs_app_1` and `dhrs_app_2` in `Up` state |
| 2. Health endpoint response | `curl -s https://dhrs.telangana.gov.in/health` |
| 3. Load balancer status | Check NIC load balancer console |
| 4. Recent errors in app log | `docker logs dhrs_app_1 --since 30m 2>&1 \| grep ERROR` |
| 5. Database reachable? | `psql -h <db_host> -U <db_user> -d dhrs_prod -c "SELECT 1;"` |

**Remediation:**
- If containers are stopped: `docker start dhrs_app_1 dhrs_app_2`
- If DB is unreachable: contact NIC DB team; check DB server status
- If load balancer issue: contact NIC network team

---

### 12.2 Facility Finder Returns No Results

| Possible Cause | Check | Resolution |
|---------------|-------|------------|
| Condition not in mapping table | Admin → Condition-Specialty Mapping | Add the condition mapping |
| All facilities for that specialty are inactive | Facility Registry → filter by specialty | Verify facilities have the specialty marked Active |
| GPS coordinates missing for facilities | Facility Registry → check GPS fields | Update GPS coordinates for affected facilities |
| All facilities have been marked at-capacity by FDA | Facility Availability log | Contact Facility Data Admins to update bed counts |
| District filter too narrow | Test with a broader search | Check if FR-FIND-07 broadening to neighboring districts is working |

---

### 12.3 SMS Not Being Delivered

Refer to Section 7.3 for SMS-specific troubleshooting.

**Quick check:**
1. Admin → System Status → SMS Gateway — is it showing "Connected"?
2. Admin → SMS Logs → find the specific Referral ID — what is the status and error code?
3. Is the DLT template still approved? Check the gateway provider's portal.

---

### 12.4 Referral PDF Not Generating

| Cause | Check | Resolution |
|-------|-------|------------|
| Object storage unreachable | App logs for storage errors | Contact NIC; check bucket access permissions |
| PDF generation service error | App logs for `pdf_generation` errors | Restart containers; check if PDF library is loaded |
| Attachment too large | User may have uploaded files > 10 MB | Enforce the 10 MB limit in configuration; existing large files may need to be cleared |

---

### 12.5 Offline Referrals Not Submitting After Reconnect

1. Ask the user which browser and device they are using
2. Check if the browser allows local storage and service workers for the DHRS domain
3. The offline queue is stored in browser local storage — if the user cleared their browser data, the queued referral is lost
4. In this case, the user must re-create the referral once they are online

**Prevention:** Brief all users during training that clearing browser data or uninstalling the browser will lose any offline-queued referrals that have not yet been submitted.

---

### 12.6 Database Performance Degradation

Signs: slow page loads, Facility Finder taking > 5 seconds, referral submission timeouts.

```bash
# Check active queries taking > 5 seconds
psql -h <db_host> -U <db_user> -d dhrs_prod -c "
SELECT pid, now() - pg_stat_activity.query_start AS duration, query
FROM pg_stat_activity
WHERE pg_stat_activity.query != '' AND now() - pg_stat_activity.query_start > interval '5 seconds'
ORDER BY duration DESC;"

# Check connection count
psql -h <db_host> -U <db_user> -d dhrs_prod -c "
SELECT count(*) FROM pg_stat_activity;"

# Check DB replication lag
psql -h <db_host> -U postgres -c "
SELECT now() - pg_last_xact_replay_timestamp() AS replication_lag;"
```

If a long-running query is blocking others:
1. Identify the PID from the query above
2. Confirm with Dev Lead before terminating
3. `SELECT pg_terminate_backend(<pid>);`

---

### 12.7 Escalation Alerts Not Being Sent to DHO

1. Verify the DHO's mobile number is correct in their user account
2. Check the SMS Gateway health (Section 7.2)
3. Check the application log for `escalation_alert` events — were they triggered?
4. Verify the escalation thresholds are configured correctly in application config (Emergency = 15 min, Urgent = 60 min)
5. Check if the DHO's number is in DND registry

---

## 13. Escalation and Support Matrix

### 13.1 Internal Escalation

| Issue Type | Level 1 | Level 2 | Level 3 |
|------------|---------|---------|---------|
| User login / OTP issue | IT Helpdesk | System Admin | — |
| Facility data question | District Admin | State Admin | — |
| Application error / slow performance | IT Lead | NIC Engineer | Dev Lead |
| Database issue | NIC Engineer | NIC DB Team | Dev Lead |
| Security incident | IT Lead | NIC Engineer | IT Director + CERT-In |
| Integration failure (SMS / 108 / eSanjeevani) | IT Lead | Dev Lead | Provider support |
| Compliance / data protection concern | IT Lead | Program Manager | Dept. of Health IT Director |

### 13.2 External Support Contacts

| Vendor / Partner | Contact Type | Contact Details |
|-----------------|-------------|-----------------|
| NIC MeghRaj Operations | Infrastructure | [NIC helpdesk — TBD] |
| SMS Gateway Provider (BSNL / MSG91) | SMS delivery issues | [Provider support — TBD] |
| GVK EMRI (108 Ambulance API) | API integration issues | [GVK EMRI technical contact — TBD] |
| eSanjeevani (NHA) | API / teleconsult issues | [NHA technical contact — TBD] |
| DLT Platform | Template registration / rejection | [DLT provider support — TBD] |
| CERT-In | Security incidents | incidents@cert-in.org.in / 1800-11-4949 |

---

## 14. Scheduled Maintenance Procedures

### 14.1 Maintenance Window

Planned maintenance is performed during: **12:00 AM – 4:00 AM IST**
This window is defined in the NFR (99.5% uptime; maintenance only in this window).

### 14.2 Pre-Maintenance Checklist

Before every maintenance window:
- [ ] All affected parties notified at least 24 hours in advance (DHOs, System Admins, Program Manager)
- [ ] Maintenance notice displayed on DHRS login page at 11:50 PM
- [ ] Database backup taken within 2 hours of maintenance start
- [ ] Rollback plan confirmed
- [ ] All required personnel available (NIC Engineer, Dev Lead if code is being deployed)

### 14.3 Zero-Downtime Operations (No Maintenance Window Required)

These operations can be performed during low-usage hours (8 PM – 10 PM) without a full maintenance window:

- Adding a new user account
- Updating facility data
- Adding a new condition-specialty mapping
- Exporting reports or audit logs
- Reviewing monitoring dashboards

### 14.4 Operations Requiring a Maintenance Window

- Deploying a new application version
- Running database schema migrations
- Updating server-level configuration (environment variables, secrets)
- Infrastructure changes (load balancer config, firewall rules)
- Database maintenance (VACUUM, REINDEX, major extension updates)

---

### 14.5 Database Maintenance (Monthly)

Once a month during a maintenance window:

```bash
# Connect to DB server via VPN
# Run VACUUM ANALYZE to update query planner statistics
psql -h <db_host> -U <db_user> -d dhrs_prod \
  -c "VACUUM ANALYZE;"

# Check table sizes — alert if any single table is growing unexpectedly
psql -h <db_host> -U <db_user> -d dhrs_prod -c "
SELECT relname AS table, pg_size_pretty(pg_total_relation_size(relid)) AS size
FROM pg_catalog.pg_statio_user_tables
ORDER BY pg_total_relation_size(relid) DESC
LIMIT 20;"
```

---

## 15. Security Operations

### 15.1 Access Control Principles

- **Least privilege:** Every user and service account has only the access required for their role
- **No shared accounts:** Every person has their own user account; service accounts are not shared between humans
- **MFA for admin access:** All system admin and NIC engineer access to the admin UI and server infrastructure requires MFA (via NIC VPN + OTP or equivalent)
- **No direct DB access from the internet:** Database is not publicly accessible; access only via NIC VPN

---

### 15.2 Secret and Credential Rotation

| Secret | Rotation Frequency | Who Rotates |
|--------|-------------------|-------------|
| Database password | Every 12 months; immediately on staff departure | NIC Engineer |
| SMS Gateway API key | Every 12 months; immediately on suspected compromise | IT Lead |
| 108 API key | Per GVK EMRI policy; annually minimum | IT Lead |
| eSanjeevani API credentials | Per NHA policy; annually minimum | IT Lead |
| Object storage access key | Every 12 months | NIC Engineer |
| TLS certificate | Before expiry (set a 30-day advance alert) | NIC Engineer |

**Process for rotation:**
1. Generate/obtain new credential from the provider
2. Update in the secrets vault
3. Restart application containers to pick up the new credential
4. Verify the integration is working (smoke test)
5. Revoke the old credential
6. Record the rotation in the Operations Log

---

### 15.3 Security Incident Response

**What constitutes a security incident:**
- Unauthorized access to patient data (confirmed or suspected)
- Credentials exposed (API key, DB password, user account compromised)
- SQL injection or XSS attack detected in logs
- Ransomware or malware on any DHRS server
- Unusual data export or bulk data access from an admin account

**Immediate actions (within 1 hour):**

1. **Contain:** Isolate the affected component — take the affected server offline if needed; revoke compromised credentials immediately
2. **Preserve:** Do not wipe logs; take a snapshot of the current server state for forensic analysis
3. **Escalate:** Notify IT Director and Program Manager immediately; do not wait for full root cause
4. **Assess scope:** Determine what data was potentially accessed and whose

**Notification obligations (DPDPA 2023 + CERT-In):**

| Notification | To Whom | Deadline |
|-------------|---------|---------|
| CERT-In incident report | CERT-In (incidents@cert-in.org.in) | Within 6 hours of knowledge of the incident |
| Affected data principal notification | Patients / users whose data was breached | Within 72 hours |
| Data Protection Board (once operational) | As required by DPDPA | Per DPDPA timelines |
| State Health Department | IT Director, Health Secretary | Immediately for any P1 incident |

---

### 15.4 WAF and Intrusion Detection

The NIC WAF (Web Application Firewall) is configured with the OWASP Core Rule Set. Review WAF logs weekly for:
- SQL injection attempts
- XSS attempts
- Unusual high-volume requests from a single IP (DDoS indicators)
- Attempts to access admin URLs without valid credentials

If the WAF blocks a legitimate request, adjust the rule carefully after confirming the request is not malicious. All WAF rule changes must be documented and approved by IT Lead.

---

## 16. Capacity Planning

### 16.1 Pilot Phase Sizing (Current)

The current infrastructure is sized for the pilot covering Nalgonda and Vikarabad districts:
- ~200 PHCs and CHCs
- ~300–500 concurrent users at peak (morning OPD hours: 9 AM – 12 PM)
- ~100–200 referrals per day during the pilot

Monitor the following metrics weekly to identify when scaling is needed:

| Metric | Action Required |
|--------|----------------|
| App server CPU > 70% during peak | Plan to add a third app server instance |
| App server memory > 75% | Investigate memory leaks; plan memory increase |
| DB connection pool > 70% | Increase connection pool limit; consider read replica offload |
| Disk usage > 60% | Request storage expansion from NIC |
| Response time p95 > 2 seconds | Performance investigation; may need DB index optimization |

---

### 16.2 State-Wide Scale Estimates

For reference, the projected scale at state-wide rollout (Phase 2):

| Metric | Pilot | State-Wide |
|--------|-------|-----------|
| PHCs | ~200 | ~2,600 |
| CHCs | ~50 | ~700 |
| Concurrent users (peak) | ~500 | ~5,000–8,000 |
| Referrals per day | ~200 | ~2,000–5,000 |
| DB size (2 years) | ~10 GB | ~200 GB |

Infrastructure scaling plan for Phase 2 will be defined based on pilot phase performance data. Preliminary recommendation: scale to 4–6 app server instances; upgrade DB server to 8 vCPU / 32 GB RAM with enhanced storage.

---

## 17. Appendix: Key Configuration Reference

### Application Configuration

| Config Key | Value / Notes | Where Stored |
|------------|--------------|--------------|
| `SESSION_TIMEOUT_MINUTES` | 30 | Application config |
| `OTP_VALIDITY_MINUTES` | 5 | Application config |
| `OTP_RATE_LIMIT_PER_HOUR` | 3 | Application config |
| `MAX_ATTACHMENT_SIZE_MB` | 10 | Application config |
| `BED_DATA_STALENESS_THRESHOLD_HOURS` | 12 | Application config |
| `EMERGENCY_ESCALATION_MINUTES` | 15 | Application config |
| `URGENT_ESCALATION_MINUTES` | 60 | Application config |
| `DB_HOST` | db.dhrs.internal | Secrets vault |
| `DB_NAME` | dhrs_prod | Secrets vault |
| `DB_USER` | dhrs_app | Secrets vault |
| `DB_PASSWORD` | [Secrets vault] | Secrets vault |
| `SMS_GATEWAY_URL` | [Provider endpoint] | Secrets vault |
| `SMS_GATEWAY_API_KEY` | [Provider API key] | Secrets vault |
| `SMS_SENDER_ID` | TGDHRS | Secrets vault |
| `SMS_OTP_TEMPLATE_ID` | [DLT Template ID] | Secrets vault |
| `SMS_PATIENT_TEMPLATE_ID` | [DLT Template ID] | Secrets vault |
| `SMS_FACILITY_ALERT_TEMPLATE_ID` | [DLT Template ID] | Secrets vault |
| `SMS_DHO_ESCALATION_TEMPLATE_ID` | [DLT Template ID] | Secrets vault |
| `AMBULANCE_API_URL` | [GVK EMRI endpoint] | Secrets vault |
| `AMBULANCE_API_KEY` | [GVK EMRI API key] | Secrets vault |
| `ESANJEEVANI_API_URL` | [NHA endpoint] | Secrets vault |
| `OBJECT_STORAGE_BUCKET` | dhrs-prod-attachments | Secrets vault |
| `LOG_LEVEL` | info (production) | Application config |

---

## 18. Appendix: Health Check and Smoke Test Scripts

### Health Check (Run anytime)

```bash
#!/bin/bash
# dhrs_health_check.sh
# Run from any machine with network access to the DHRS URL

BASE_URL="https://dhrs.telangana.gov.in"

echo "=== DHRS Health Check — $(date) ==="

# 1. Login page
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 "$BASE_URL/login")
[ "$HTTP_CODE" == "200" ] && echo "✓ Login page: OK ($HTTP_CODE)" || echo "✗ Login page: FAIL ($HTTP_CODE)"

# 2. Health endpoint
HEALTH=$(curl -s --max-time 5 "$BASE_URL/health")
echo $HEALTH | grep -q '"status":"ok"' \
  && echo "✓ Health endpoint: OK" \
  || echo "✗ Health endpoint: FAIL — Response: $HEALTH"

# 3. HTTPS redirect
HTTP_REDIRECT=$(curl -s -o /dev/null -w "%{redirect_url}" "http://dhrs.telangana.gov.in/")
echo "$HTTP_REDIRECT" | grep -q "https://" \
  && echo "✓ HTTPS redirect: OK" \
  || echo "✗ HTTPS redirect: FAIL — No redirect to HTTPS"

echo "=== Health check complete ==="
```

---

### Container Status Check

```bash
#!/bin/bash
# Run on app servers via NIC VPN

echo "=== Container Status ==="
docker ps --filter "name=dhrs_app" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "=== Last 20 error log lines ==="
docker logs dhrs_app_1 --tail 100 2>&1 | grep '"level":"error"' | tail -20
```

---

### Database Connectivity Check

```bash
#!/bin/bash
# Run from app server or DB admin machine via NIC VPN

echo "=== DB Connectivity ==="
psql -h <db_host> -U <db_user> -d dhrs_prod -c "SELECT 'DB OK' AS status, now() AS current_time;" 2>&1

echo ""
echo "=== Table Row Counts ==="
psql -h <db_host> -U <db_user> -d dhrs_prod -c "
SELECT 'referrals' AS tbl, COUNT(*) FROM referrals
UNION ALL SELECT 'patients', COUNT(*) FROM patients
UNION ALL SELECT 'facilities', COUNT(*) FROM facilities
UNION ALL SELECT 'users', COUNT(*) FROM users;" 2>&1

echo ""
echo "=== Replication Lag ==="
psql -h <db_host> -U postgres -c "
SELECT now() - pg_last_xact_replay_timestamp() AS replication_lag;" 2>&1
```

---

*End of Operational Guide*

---

*Version 1.0 — June 30, 2026*
*Department of Health, Medical and Family Welfare, Government of Telangana / NIC Telangana*
*Internal document — IT Operations use only*
*For emergency support: IT Lead — [TBD] | NIC Engineer — [TBD]*
