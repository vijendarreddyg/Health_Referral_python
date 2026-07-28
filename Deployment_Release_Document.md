# Deployment and Release Document
## Digital Hospital Referral System (DHRS)
### Department of Health, Medical and Family Welfare, Telangana

---

**Document Version:** 1.0
**Date:** June 30, 2026
**Status:** Draft for Review
**Prepared For:** Department of Health, Medical and Family Welfare, Telangana / NIC Telangana
**Based On:** BRD v1.2 — Digital Hospital Referral System

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-06-30 | Program Management | Initial draft |

---

## Table of Contents

1. [Document Purpose and Scope](#1-document-purpose-and-scope)
2. [System Overview](#2-system-overview)
3. [Infrastructure Architecture](#3-infrastructure-architecture)
4. [Environment Strategy](#4-environment-strategy)
5. [Pre-Deployment Checklist](#5-pre-deployment-checklist)
6. [Deployment Procedure](#6-deployment-procedure)
7. [Configuration and Secrets Management](#7-configuration-and-secrets-management)
8. [Database Setup and Migration](#8-database-setup-and-migration)
9. [Third-Party Integration Activation](#9-third-party-integration-activation)
10. [Post-Deployment Verification](#10-post-deployment-verification)
11. [Release Plan — Pilot Rollout](#11-release-plan--pilot-rollout)
12. [Rollback Procedure](#12-rollback-procedure)
13. [Monitoring and Alerting](#13-monitoring-and-alerting)
14. [Incident Response](#14-incident-response)
15. [Ongoing Release Management](#15-ongoing-release-management)
16. [Contacts and Responsibilities](#16-contacts-and-responsibilities)
17. [Appendix: Deployment Runbook](#17-appendix-deployment-runbook)

---

## 1. Document Purpose and Scope

This document defines the deployment and release procedures for the **Digital Hospital Referral System (DHRS)** — a web-based platform for government healthcare staff in Telangana to create digital patient referrals, identify appropriate receiving facilities, and communicate referral details via SMS.

**This document covers:**
- Infrastructure architecture and environment strategy
- Step-by-step deployment procedures for each environment
- Pre- and post-deployment verification checklists
- Pilot release plan (Phase 1: 2–3 districts)
- Rollback procedures
- Monitoring, alerting, and incident response
- Ongoing release cadence and change management

**This document does not cover:**
- Application development or code architecture
- User training (covered in the Training Plan)
- UAT test execution (covered in the UAT Document)
- Phase 2 features (ABHA integration, Employee ID authentication)

---

## 2. System Overview

| Item | Detail |
|------|--------|
| **Application Type** | Responsive web application (no native mobile app in Phase 1) |
| **Primary Users** | Healthcare staff at government facilities across Telangana |
| **Access Model** | Browser-based; Chrome 90+, Firefox 88+, Samsung Internet 14+, Safari 14+ |
| **Hosting** | NIC MeghRaj Government Cloud (mandatory for health data) |
| **Deployment Model** | Containerized application (Docker); orchestrated via NIC-approved container platform |
| **Database** | Relational RDBMS (PostgreSQL recommended); encrypted at rest (AES-256) |
| **Integrations** | SMS Gateway (DLT registered), 108 Ambulance API (GVK EMRI), eSanjeevani API |
| **Offline Support** | Progressive Web App (PWA) capabilities; browser-based local storage for offline form queuing |
| **Compliance** | DPDPA 2023, GIGW v2.0, NIC MeghRaj data classification, MoHFW 10-year retention |
| **API Standard** | FHIR R4 compliant API layer |

---

## 3. Infrastructure Architecture

### 3.1 Component Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        NIC MeghRaj Cloud                            │
│                                                                     │
│  ┌──────────────┐    ┌──────────────────┐    ┌──────────────────┐  │
│  │   CDN /      │    │   Application    │    │   Database       │  │
│  │   WAF        │───▶│   Server(s)      │───▶│   Server         │  │
│  │  (NIC-DDOS   │    │  (Docker /       │    │  (PostgreSQL,    │  │
│  │   Shield)    │    │   App Tier)      │    │   AES-256)       │  │
│  └──────────────┘    └──────────────────┘    └──────────────────┘  │
│         ▲                    │                        │             │
│         │                    ▼                        ▼             │
│  ┌──────────────┐    ┌──────────────────┐    ┌──────────────────┐  │
│  │   Load       │    │   File / Object  │    │   Backup /       │  │
│  │   Balancer   │    │   Storage        │    │   Snapshot       │  │
│  │  (TLS 1.2+)  │    │  (Attachments,  │    │   Service        │  │
│  └──────────────┘    │   PDF exports)   │    └──────────────────┘  │
│                      └──────────────────┘                          │
└─────────────────────────────────────────────────────────────────────┘
         │
         ▼  External integrations (TLS only)
┌─────────────────────────────────────────────────────────────────────┐
│  SMS Gateway         108 API (GVK EMRI)     eSanjeevani API        │
│  (DLT-registered,    (REST / mock in UAT)   (REST / deep link)     │
│   TRAI compliant)                                                   │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.2 Server Sizing (Pilot — 2–3 Districts)

| Component | Specification | Quantity |
|-----------|--------------|----------|
| **Application Server** | 4 vCPU, 8 GB RAM, 100 GB SSD | 2 (active-active behind load balancer) |
| **Database Server** | 4 vCPU, 16 GB RAM, 500 GB SSD (encrypted) | 1 primary + 1 replica |
| **Load Balancer** | NIC-managed (shared or dedicated) | 1 |
| **Object Storage** | Minimum 1 TB (attachments, PDF exports, import files) | NIC-managed |
| **Backup Storage** | Minimum 2 TB (database daily snapshots, 90-day retention) | NIC-managed |

> Sizing is for the pilot covering Nalgonda and Vikarabad districts (~200 PHCs, ~50 CHCs). Scale-up plan for state-wide rollout to be defined before Phase 2.

### 3.3 Network and Security Requirements

| Requirement | Detail |
|-------------|--------|
| **TLS** | TLS 1.2 minimum on all external and internal connections; TLS 1.3 preferred |
| **HTTPS enforcement** | All HTTP requests redirected to HTTPS; HSTS header set |
| **Firewall rules** | Application servers accessible only via load balancer; DB server accessible only from app server subnet; no direct public DB access |
| **WAF** | NIC DDoS Shield or equivalent WAF on ingress; OWASP Core Rule Set enabled |
| **VPN** | Admin SSH access to servers via NIC VPN only; no direct public SSH |
| **Data at rest** | Database encrypted AES-256; object storage encrypted at rest |
| **Secrets** | No credentials in code or environment variable files; use NIC-approved secrets management (Vault or equivalent) |

---

## 4. Environment Strategy

DHRS uses four environments. Each is isolated — no shared databases or credentials across environments.

| Environment | Purpose | Data | Access |
|-------------|---------|------|--------|
| **Development (DEV)** | Active development; feature branches | Synthetic data only | Development team only |
| **Staging / QA** | QA testing; integration testing with mock external APIs | Anonymized synthetic data | Dev team + QA team |
| **UAT** | User acceptance testing with actual healthcare staff | Seeded test data (no real patient data) | Dev team + QA + UAT participants |
| **Production (PROD)** | Live pilot for Nalgonda and Vikarabad districts | Real patient and facility data | Healthcare staff in pilot districts + admins |

### Environment-Specific Configuration Differences

| Configuration | DEV | QA / UAT | PROD |
|---------------|-----|----------|------|
| SMS Gateway | Mock (log only) | Test DLT sender ID (limited) | Production DLT sender ID |
| 108 API | Mock/stub | Sandbox endpoint | Production GVK EMRI endpoint |
| eSanjeevani | Mock/stub | Sandbox | Production endpoint |
| Debug/verbose logging | On | On | Off (structured logs only) |
| Error detail in UI | Full stack trace | Full stack trace | Generic error message only |
| Database | Dev DB | QA DB | Prod DB (encrypted, replicated) |
| OTP delivery | Console/log | Test SIMs only | Production TRAI-registered gateway |

---

## 5. Pre-Deployment Checklist

Complete all items before initiating any deployment to UAT or Production.

### 5.1 Code and Build Readiness

- [ ] All features for this release are merged to the release branch
- [ ] No open Critical or High defects from QA test cycle
- [ ] Unit and integration tests pass with ≥ 90% coverage on critical modules
- [ ] Static code analysis (SAST) scan completed; no High/Critical findings open
- [ ] Dependency vulnerability scan completed; no known Critical CVEs in dependencies
- [ ] Docker image built and tagged with the release version (e.g., `dhrs:1.0.0`)
- [ ] Docker image pushed to NIC-approved container registry
- [ ] Release notes drafted (features, fixes, known issues)

### 5.2 Infrastructure Readiness

- [ ] NIC MeghRaj environment provisioned and accessible
- [ ] SSL/TLS certificate issued for the production domain; validity confirmed
- [ ] Domain name configured and DNS propagated
- [ ] Load balancer health checks configured
- [ ] Firewall rules reviewed and applied
- [ ] WAF rules configured and tested (non-blocking mode first, then blocking)
- [ ] Database server provisioned; encryption at rest confirmed
- [ ] Object storage bucket created with appropriate access policy
- [ ] Backup schedule configured (daily automated snapshots)
- [ ] VPN access for admin team confirmed

### 5.3 Configuration and Secrets

- [ ] All environment-specific configuration values set in the secrets/config store (not in code)
- [ ] Production SMS gateway API key provisioned and tested
- [ ] SMS sender ID DLT-registered and approved by TRAI
- [ ] 108 API production credentials received from GVK EMRI and stored securely
- [ ] eSanjeevani API production endpoint and credentials confirmed
- [ ] OTP SMS template approved by DLT platform
- [ ] Patient SMS template (bilingual Telugu + English) approved by DLT platform
- [ ] Facility notification SMS template approved by DLT platform

### 5.4 Data Readiness

- [ ] Pilot district facility master data prepared (Nalgonda + Vikarabad government facilities)
- [ ] Facility data validated (addresses, GPS coordinates, tier, specialties, bed counts)
- [ ] Condition-to-specialty mapping table configured by clinical team
- [ ] System Administrator user accounts created for NIC/IT staff
- [ ] Pilot district System Admin accounts created
- [ ] Facility Data Administrator accounts created for each pilot facility
- [ ] Initial user account list received from District Health Officers

### 5.5 Compliance and Approvals

- [ ] Data Processing Agreement (DPA) signed with NIC for MeghRaj hosting
- [ ] Data Protection Impact Assessment (DPIA) completed per DPDPA 2023
- [ ] State IT Department sign-off on security posture
- [ ] Department of Health program sign-off on pilot go-live
- [ ] UAT sign-off completed and received from all module owners (see UAT Document)

### 5.6 Communication and Training

- [ ] Go-live communication sent to pilot district DHOs and Medical Superintendents
- [ ] Training completed for: System Admins, Facility Data Admins, Medical Officers, ANMs, Receiving Specialists, Counter Staff
- [ ] Help desk / support contact shared with all pilot facility staff
- [ ] Rollback communication plan agreed (who to notify, how quickly)

---

## 6. Deployment Procedure

### 6.1 Release Versioning

DHRS follows **Semantic Versioning**: `MAJOR.MINOR.PATCH`

| Version Type | When Used | Example |
|-------------|-----------|---------|
| MAJOR | Breaking changes; significant new capability set | 2.0.0 |
| MINOR | New features; backward compatible | 1.1.0 |
| PATCH | Bug fixes; no new features | 1.0.1 |

Initial pilot release: **v1.0.0**

---

### 6.2 Deployment to UAT Environment

**Who performs:** NIC/IT team with Dev team support
**When:** After QA sign-off; before UAT begins
**Estimated duration:** 2–3 hours

| Step | Action | Owner | Verify |
|------|--------|-------|--------|
| U1 | Notify all parties: UAT deployment starting; UAT environment temporarily unavailable | IT Lead | Notifications sent |
| U2 | Take a snapshot of the existing UAT database (if any prior data exists) | NIC Engineer | Snapshot confirmed |
| U3 | Pull the release-candidate Docker image from container registry | NIC Engineer | Image pulled: `dhrs:1.0.0-rc` |
| U4 | Apply database migrations for this release (run migration scripts in order) | NIC Engineer + Dev | Migration scripts complete without error |
| U5 | Deploy Docker containers to UAT app servers (rolling restart) | NIC Engineer | Containers are running: `docker ps` shows healthy |
| U6 | Apply UAT-specific configuration (mock SMS, mock 108, test DLT sender) | NIC Engineer | Config verified |
| U7 | Seed UAT test data (test users, facilities, patients as per UAT Test Data section) | Dev/QA | Seed script completes; test accounts accessible |
| U8 | Run smoke tests (see Section 10.1) | QA Lead | All smoke tests pass |
| U9 | Notify UAT participants: environment is ready | IT Lead | Notification sent |

---

### 6.3 Deployment to Production Environment

**Who performs:** NIC/IT team; Dev team on standby
**When:** After UAT sign-off; scheduled maintenance window
**Maintenance window:** 12:00 AM – 4:00 AM IST (per NFR availability requirement)
**Estimated duration:** 3–4 hours
**Go / No-Go decision time:** 11:45 PM IST (15 minutes before window opens)

#### Go / No-Go Decision Checklist

Before opening the maintenance window, the Release Manager confirms:

- [ ] All pre-deployment checklist items in Section 5 are complete
- [ ] UAT sign-off document is signed by all required stakeholders
- [ ] No Critical defects are open
- [ ] Database backup completed within the last 2 hours
- [ ] Rollback procedure reviewed and rollback team is on standby
- [ ] Support team is briefed and on call for go-live day
- [ ] All required personnel are available (NIC Engineer, Dev Lead, IT Lead)

If any item is unchecked → **No-Go**: reschedule the deployment window.

#### Production Deployment Steps

| Step | Action | Owner | Verify |
|------|--------|-------|--------|
| P1 | 11:50 PM: Post maintenance notice on the DHRS login page: "System maintenance in progress — available from 4:00 AM" | IT Lead | Notice visible on login page |
| P2 | 12:00 AM: Take full database backup (snapshot) and confirm backup is stored in backup storage | NIC Engineer | Backup timestamp confirmed; size matches expectation |
| P3 | Record current application version: note the running Docker image tag | NIC Engineer | Current tag recorded (for rollback reference) |
| P4 | Pull the production Docker image from container registry | NIC Engineer | `docker pull dhrs:1.0.0` successful |
| P5 | Run database migration scripts in sequence; verify each migration completes without error | NIC Engineer + Dev Lead | Migration log shows all steps: OK |
| P6 | Deploy new Docker containers to App Server 1 (rolling); wait for health check to pass | NIC Engineer | Health check: HTTP 200 on `/health` endpoint |
| P7 | Deploy new Docker containers to App Server 2 (rolling); wait for health check to pass | NIC Engineer | Health check: HTTP 200 on `/health` endpoint |
| P8 | Apply production configuration: production SMS gateway, 108 API, eSanjeevani endpoint, debug logging off | NIC Engineer | Config file / secrets verified |
| P9 | Run post-deployment smoke tests (Section 10.1) on production | Dev Lead | All smoke tests pass |
| P10 | Run post-deployment verification checklist (Section 10.2) | Dev Lead + IT Lead | All items verified |
| P11 | Remove maintenance notice; DNS remains pointed to production | IT Lead | Login page accessible; maintenance notice gone |
| P12 | Send go-live notification to DHOs, Medical Superintendents, and System Admins in pilot districts | Program Manager | Notifications sent |
| P13 | Monitor dashboards and error logs for the first 2 hours post-deployment | NIC Engineer + Dev Lead | No spike in error rates; response times normal |

**If any step fails:** Initiate rollback procedure (Section 12) immediately. Do not attempt to fix forward during the deployment window unless the issue is trivial and the Dev Lead approves.

---

## 7. Configuration and Secrets Management

### 7.1 Configuration Categories

| Category | Items | Storage |
|----------|-------|---------|
| **Application config** | App base URL, session timeout (30 min), OTP validity (5 min), OTP rate limit (3/hour), max attachment size (10 MB), bed staleness threshold (12 hours) | Config file or environment variable |
| **Database credentials** | Host, port, DB name, username, password | Secrets vault (never in code or config files) |
| **SMS Gateway** | API endpoint, API key, DLT sender ID, OTP template ID, patient SMS template ID, facility alert template ID | Secrets vault |
| **108 API (GVK EMRI)** | API endpoint, API key | Secrets vault |
| **eSanjeevani** | API endpoint, client ID, client secret | Secrets vault |
| **Object storage** | Bucket name, access key, secret key, endpoint | Secrets vault |
| **Encryption keys** | AES-256 key for data at rest (managed by NIC KMS or equivalent) | Key management service — never in application config |

### 7.2 Configuration Rules

- No credentials, API keys, or secrets are stored in the source code repository
- No credentials are stored in Docker images
- All secrets are injected at runtime via the secrets management system
- Secrets are rotated: annually at minimum; immediately on any suspected compromise
- Access to the secrets vault is restricted to NIC Engineer and IT Lead; requires MFA

### 7.3 SMS DLT Template Reference

| Template Purpose | Template ID | Content Summary |
|-----------------|-------------|-----------------|
| OTP to healthcare staff | [Assigned by DLT platform] | "Your DHRS OTP is [OTP]. Valid for 5 minutes. Do not share. — Health Dept Telangana" |
| Patient referral SMS | [Assigned by DLT platform] | Bilingual (Telugu + English): Referral ID, facility name and address, department, urgency, contact number |
| Facility alert SMS | [Assigned by DLT platform] | "New referral [ID] from [Facility]. Patient: [Name]. Condition: [Condition]. Urgency: [Level]. Login to DHRS to acknowledge." |
| DHO escalation SMS | [Assigned by DLT platform] | "DHRS Alert: Referral [ID] to [Facility] unacknowledged after [X] minutes. Please follow up." |

> All template IDs and content must be registered and approved on the DLT platform before production deployment. This is a hard prerequisite — SMS cannot be sent without approved templates.

---

## 8. Database Setup and Migration

### 8.1 Database Requirements

| Item | Specification |
|------|--------------|
| Engine | PostgreSQL 14+ (or NIC-approved equivalent) |
| Encryption at rest | AES-256 (enabled at storage level) |
| Encryption in transit | TLS 1.2+ for all connections from app to DB |
| Character set | UTF-8 (required for Telugu Unicode support) |
| Collation | `en_US.UTF-8` (or equivalent Unicode-aware collation) |
| Time zone | `Asia/Kolkata` (IST) set as DB default timezone |
| Backups | Daily automated snapshots; 90-day retention; restore tested before go-live |
| Replication | Primary-replica replication; replica used for read-heavy analytics queries |

### 8.2 Core Database Schema — Entity Summary

The following tables are created by migration scripts. This section provides a reference for DBAs.

| Table | Purpose |
|-------|---------|
| `users` | Healthcare staff accounts (role, facility, mobile hash) |
| `facilities` | Government facility registry (all 6 tiers) |
| `facility_availability` | Current bed counts per facility (updated by FDA) |
| `facility_specialties` | Active specialties and diagnostic services per facility |
| `specialties` | Master specialty list |
| `condition_specialty_map` | Condition/symptom to required specialty mapping (configurable) |
| `patients` | Patient demographics (Aadhaar stored masked/tokenised) |
| `referrals` | Core referral records |
| `referral_status_log` | Audit trail of all referral status changes |
| `referral_outcomes` | Clinical outcomes recorded by receiving specialist |
| `sms_log` | SMS send events (masked recipient, status, timestamp) |
| `ambulance_requests` | 108 dispatch records linked to referrals |
| `teleconsult_sessions` | eSanjeevani session records linked to referrals |
| `import_log` | Facility bulk import history |
| `audit_log` | Full system audit trail (user actions, IP, timestamp) |

### 8.3 Migration Strategy

- Migrations are numbered sequentially: `V001__create_users.sql`, `V002__create_facilities.sql`, etc.
- Migration tool: Flyway or Liquibase (NIC-approved; to be confirmed)
- Migrations are **always forward-only** in production; no destructive rollback migrations
- Each migration must be reviewed and approved by the Dev Lead before inclusion in a release
- Migration scripts run automatically as part of the deployment step P5
- If any migration fails, deployment is halted and rollback initiated

### 8.4 Initial Data Load (Go-Live Day)

The following data must be loaded after the schema is created and before the system goes live:

| Data | Source | Load Method |
|------|--------|-------------|
| Pilot district facilities (Nalgonda + Vikarabad) | Validated Excel from State Health Dept / field survey | Bulk import tool (FR-FAC-03) or direct SQL seed script |
| Facility specialties and bed totals | Same source | Same as above |
| Condition-to-specialty mapping | Defined by clinical committee | Admin UI (FR-FIND-06) or SQL seed |
| System Administrator accounts | IT/NIC team list | SQL seed or Admin UI |
| Pilot District Admin accounts | DHO-provided list | Admin UI |
| Facility Data Administrator accounts | Facility-provided list | Admin UI |

---

## 9. Third-Party Integration Activation

### 9.1 SMS Gateway

| Item | Action Required |
|------|----------------|
| Provider | BSNL / MSG91 or NIC-approved TRAI-registered gateway |
| DLT registration | Register entity (Department of Health, Telangana) and all SMS templates on the DLT platform; obtain Template IDs |
| Sender ID | Obtain approved Sender ID (e.g., `TGDHRS`) from DLT |
| API credentials | Obtain API key from gateway provider; store in secrets vault |
| Testing | Send test OTP and patient SMS from UAT environment; verify delivery and Telugu rendering |
| Go-live switch | Update production config to use production API key and approved Sender ID |

### 9.2 108 Ambulance API (GVK EMRI)

| Item | Action Required |
|------|----------------|
| API readiness | Confirm with GVK EMRI whether production REST API is available; obtain API documentation and endpoint |
| Credentials | Obtain API key / authentication token from GVK EMRI |
| Integration test | Test dispatch request with sandbox using a test referral; verify payload format: pickup address, destination address, patient name, Referral ID |
| Fallback | If API is not yet available at go-live, the system displays the 108 helpline number (FR-AMB-04); note this as a known limitation in go-live communication |
| Go-live switch | Update production config to the production GVK EMRI endpoint |

### 9.3 eSanjeevani Integration

| Item | Action Required |
|------|----------------|
| API / deep link | Obtain from eSanjeevani team: either a REST API or a deep link URL pattern that launches a teleconsult session with a pre-authenticated doctor |
| Session outcome callback | Confirm how eSanjeevani communicates session outcome back to DHRS (webhook or polling) |
| Integration test | End-to-end test in UAT: launch teleconsult → receive outcome → convert to referral |
| Go-live switch | Update production config to the production eSanjeevani endpoint |

### 9.4 Integration Health at Go-Live

Before removing the maintenance notice (Step P11), verify each integration responds correctly:

| Integration | Verification |
|-------------|-------------|
| SMS Gateway | Send a test OTP to an internal test mobile; verify receipt within 60 seconds |
| 108 API | Send a test dispatch request to the production endpoint; verify it returns HTTP 200 (no actual ambulance dispatched; coordinate with GVK EMRI for a production smoke-test approach) |
| eSanjeevani | Verify the production deep link / API endpoint responds; launch a short test session if possible |

---

## 10. Post-Deployment Verification

### 10.1 Smoke Tests (Run After Every Deployment)

These are quick checks to confirm the system is up and basic functions work. Run immediately after deployment, before announcing availability.

| # | Check | How | Expected |
|---|-------|-----|----------|
| S1 | Application is reachable | Open the DHRS URL in browser | Login page loads within 3 seconds |
| S2 | HTTPS is enforced | Open the HTTP (non-HTTPS) URL | Automatically redirected to HTTPS |
| S3 | Login works | Log in with a test System Admin account | Dashboard loads; no errors |
| S4 | Database is connected | Attempt to load the Facility Registry page | Facility list displays correctly |
| S5 | Facility Finder returns results | Search for "High-risk pregnancy" | Results load within 3 seconds |
| S6 | SMS gateway reachable (PROD only) | Trigger a test OTP for a test mobile | OTP received within 60 seconds |
| S7 | File upload works | Attach a small PDF to a test referral | File uploads without error |
| S8 | Telugu language toggle | Switch UI to Telugu | All labels render in Telugu script |
| S9 | Audit log is writing | Perform any action; check audit log | Action appears in audit log with timestamp |
| S10 | Health check endpoint | GET `/health` | HTTP 200; `{ "status": "ok" }` |

### 10.2 Post-Deployment Verification Checklist

Perform after smoke tests pass, before go-live announcement.

**Application**
- [ ] All navigation links resolve without 404 errors
- [ ] Error pages (404, 500) display a generic message — no stack traces or internal paths
- [ ] Mobile responsiveness confirmed at 360 px width on Android Chrome

**Security**
- [ ] HSTS header present in HTTP response
- [ ] Content-Security-Policy header present
- [ ] No sensitive data (passwords, API keys) returned in any API response
- [ ] Aadhaar numbers display as masked in all patient views

**Data**
- [ ] Pilot facility data is present and correct in the Facility Registry
- [ ] Condition-to-specialty mapping returns correct results for key test conditions
- [ ] System Admin can create a new user account
- [ ] Facility Data Admin can update bed counts

**Integrations (Production)**
- [ ] OTP SMS delivered to test SIM within 60 seconds
- [ ] Patient SMS (bilingual) delivered to test SIM; Telugu script renders correctly
- [ ] 108 API endpoint responds; ambulance status updates in the UI
- [ ] eSanjeevani deep link/API is reachable

**Monitoring**
- [ ] Application monitoring dashboard is active and showing metrics
- [ ] Error rate is below 1% on smoke test transactions
- [ ] Database connection pool shows healthy connections

---

## 11. Release Plan — Pilot Rollout

### 11.1 Phased Release Strategy

The Phase 1 pilot follows a three-stage rollout to reduce risk and allow learning before broader deployment.

| Stage | Districts | Facilities | Timeline | Users |
|-------|-----------|------------|----------|-------|
| **Stage 1 — Controlled Pilot** | Nalgonda | 5 PHCs, 2 CHCs, 1 DH (selected) | Month 1 of go-live | ~50 healthcare staff |
| **Stage 2 — Expanded Pilot** | Nalgonda (full) + Vikarabad | All PHCs and CHCs in both districts | Month 2–3 | ~300 healthcare staff |
| **Stage 3 — Phase 1 Complete** | All pilot districts; ready for state-wide scale | All government facilities in pilot districts | Month 4–6 | ~500+ staff |

### 11.2 Stage 1 — Controlled Pilot (Month 1)

**Objective:** Validate that the core referral workflow works in real field conditions with a small, supervised group of users.

**Selected facilities for Stage 1 (indicative):**
- PHC Miryalaguda, PHC Nalgonda Town, PHC Nakrekal, PHC Devarakonda, PHC Huzurnagar
- CHC Nalgonda, CHC Miryalaguda
- District Hospital Nalgonda

**Activities:**
- Dedicated support representative available on-site at select facilities for the first 2 weeks
- Daily check-in call with Stage 1 facilities: What worked? What didn't? Any confusion?
- Defects reported by users triaged within 24 hours; Critical fixes released as patch within 48 hours
- Weekly summary report to DHO Nalgonda and Program Management

**Stage 1 Go/No-Go to Stage 2:**
- Minimum 20 referrals created digitally in the first 2 weeks with no Critical defects
- User feedback indicates staff can complete the referral workflow without external assistance
- SMS delivery rate ≥ 95%
- No data integrity issues reported

### 11.3 Stage 2 — Expanded Pilot (Month 2–3)

**Objective:** Expand to all facilities in Nalgonda and add Vikarabad district; validate at scale.

**Activities:**
- Facility Data Administrators at all Stage 2 facilities are trained and performing twice-daily bed updates
- District-level reporting reviewed weekly by DHOs
- Any pattern defects from Stage 1 are resolved before Stage 2 launch
- 108 and eSanjeevani integrations confirmed working in field conditions
- Helpdesk contact established for self-service support (phone + email)

### 11.4 Stage 3 — Phase 1 Completion (Month 4–6)

**Objective:** System is stable and ready for state-wide rollout planning.

**Activities:**
- State-level analytics dashboard reviewed by State Health Department
- Lessons learned documented for state-wide scale-up
- Infrastructure scaling assessment: confirm production servers can support all 33 districts
- Phase 2 features (ABHA, Employee ID auth) scoped and planned

### 11.5 State-Wide Rollout (Post Phase 1)

State-wide rollout to all 33 districts is planned for Phase 2 (Months 12–24). The deployment approach will be:
- District-by-district rollout in batches of 5–6 districts
- Priority order based on: readiness of Facility Data Administrators, DHO engagement, connectivity infrastructure
- Tribal districts (Adilabad, Kumuram Bheem) handled with extra offline-resilience testing before rollout

---

## 12. Rollback Procedure

### 12.1 When to Initiate Rollback

Initiate rollback if any of the following occur after deployment:

- A Critical defect is discovered that blocks the core referral creation or login workflow
- Data corruption or data loss is detected
- The system error rate exceeds 5% of requests sustained for more than 5 minutes post-deployment
- A security vulnerability is identified that could expose patient data
- Smoke tests fail and the issue cannot be resolved within 30 minutes

**Decision authority:** The IT Lead and Dev Lead must both agree to initiate rollback. If they disagree, the Release Manager (Program Management) makes the final call.

### 12.2 Rollback Steps

| Step | Action | Owner | Verify |
|------|--------|-------|--------|
| R1 | Announce rollback decision to all parties on the deployment call | Release Manager | Team acknowledged |
| R2 | Post a maintenance notice on the DHRS login page | IT Lead | Notice visible |
| R3 | Stop the current Docker containers on both app servers | NIC Engineer | Containers stopped |
| R4 | Roll back the Docker image to the previous version (the tag recorded in Step P3) | NIC Engineer | Previous image running |
| R5 | If database migrations were run: restore the database from the pre-deployment snapshot taken in Step P2 | NIC Engineer | DB restore confirmed; check row counts match pre-deployment |
| R6 | Restart app containers with the restored configuration | NIC Engineer | Containers healthy |
| R7 | Run smoke tests against the rolled-back version | Dev Lead | All smoke tests pass |
| R8 | Remove maintenance notice | IT Lead | Login page accessible |
| R9 | Notify all stakeholders: rollback complete; system is on previous version | Release Manager | Notifications sent |
| R10 | Initiate incident report; root cause analysis to begin within 24 hours | Dev Lead | Incident logged |

### 12.3 Rollback Decision Timeline

| Time Since Deployment | Action |
|-----------------------|--------|
| 0–30 min | Attempt to resolve in place; if not resolved, initiate rollback |
| 30–60 min | Initiate rollback immediately |
| 60 min+ (Stage 1 only) | Rollback at IT Lead discretion; consider impact on active users |
| Production with live patient data | Rollback immediately on any data integrity or security issue; no grace period |

---

## 13. Monitoring and Alerting

### 13.1 Metrics to Monitor

| Category | Metric | Warning Threshold | Critical Threshold |
|----------|--------|------------------|--------------------|
| **Availability** | Application uptime | — | < 99.5% over 24 hours |
| **Error rate** | HTTP 5xx errors | > 1% of requests | > 5% of requests |
| **Response time** | Facility Finder p95 response | > 3 seconds | > 5 seconds |
| **Response time** | Referral submission p95 | > 5 seconds | > 10 seconds |
| **Database** | DB query time p95 | > 500 ms | > 2 seconds |
| **Database** | DB connection pool exhaustion | > 70% used | > 90% used |
| **SMS delivery** | SMS delivery failure rate | > 5% | > 15% |
| **Disk** | Application server disk usage | > 70% | > 90% |
| **Memory** | Application server memory | > 75% | > 90% |
| **Offline queue** | Referrals queued for > 1 hour | Any | — |
| **Stale bed data** | Facilities with bed data > 12 hours | — | Log for DHO reporting |

### 13.2 Alerting

| Alert | Recipient | Channel | Response |
|-------|-----------|---------|----------|
| Critical application error spike | NIC Engineer, Dev Lead, IT Lead | SMS + Email | Acknowledge within 15 minutes |
| Application downtime | IT Lead, Program Manager | SMS + Email | Acknowledge within 10 minutes |
| Database failure | NIC Engineer | SMS + Email | Acknowledge within 10 minutes |
| High SMS failure rate | IT Lead, SMS Gateway contact | Email | Investigate within 30 minutes |
| Disk > 90% | NIC Engineer | Email | Resolve within 2 hours |
| Unacknowledged Emergency referral (> 15 min) | DHO (in-app + SMS) | Built-in DHRS alert | DHO follows up with facility |

### 13.3 Logging

| Log Type | What Is Captured | Retention |
|----------|-----------------|-----------|
| **Application log** | Errors, warnings, key events (structured JSON) | 90 days |
| **Audit log** | All user actions: login, referral create/update, bed data changes, SMS trigger, imports — with user ID, role, IP, timestamp | 10 years (per MoHFW) |
| **Access log** | HTTP requests to the application (no PII in URLs) | 90 days |
| **Database log** | Slow queries (> 500 ms), connection events | 30 days |
| **Integration log** | SMS Gateway, 108 API, eSanjeevani API calls — request/response summary, no PII in payload logs | 90 days |

**Important:** No PII (patient name, mobile number, Aadhaar) is written to any log file. Referral IDs may appear in logs. User IDs (numeric) may appear in logs.

### 13.4 Monitoring Dashboard

The following dashboards should be set up in the NIC-approved monitoring tool (e.g., Prometheus + Grafana, or NIC-provided equivalent):

- **Application Health:** Uptime, error rate, request volume, response times
- **Database Health:** Query times, connections, replication lag
- **SMS Health:** Send volume, delivery rate, failure rate by template
- **Integration Health:** 108 API and eSanjeevani API response rates
- **Referral Activity:** Referrals created per hour, by district, by urgency (operational view)

---

## 14. Incident Response

### 14.1 Severity Classification

| Severity | Definition | Example |
|----------|------------|---------|
| **P1 — Critical** | System is down or core workflow (login, referral creation, Emergency notifications) is completely broken | Login page returns 500; Emergency referral not delivered to receiving facility |
| **P2 — High** | Major feature broken; significant impact on users; workaround not practical | Facility Finder returns no results; SMS not being sent for any referral |
| **P3 — Medium** | Feature impaired but workaround exists; limited user impact | PDF export not working; bulk import failing but manual entry works |
| **P4 — Low** | Minor issue; cosmetic or edge case; no clinical workflow impact | Wrong label in Telugu; incorrect date format in a report |

### 14.2 Response Times

| Severity | Acknowledgement | First Response / Update | Target Resolution |
|----------|----------------|------------------------|-------------------|
| P1 | 10 minutes | 30 minutes | 2 hours |
| P2 | 30 minutes | 2 hours | 8 hours (same business day) |
| P3 | 2 hours | Next business day | 5 business days |
| P4 | Next business day | Next sprint | Next release |

### 14.3 Incident Response Process

```
Incident detected (monitoring alert or user report)
                |
        IT Lead acknowledges; opens incident ticket
                |
        Severity assessed by IT Lead + Dev Lead
                |
       ┌────────┴────────┐
      P1/P2             P3/P4
       |                  |
  Incident bridge     Ticket assigned to
  call started        next sprint cycle
  (IT Lead, Dev Lead,
   NIC Engineer)
       |
  Root cause identified?
       |
   Yes ─── Apply fix or rollback (Section 12)
   No  ─── Escalate to Dev Lead; consider rollback if P1
       |
  Resolution verified via smoke tests
       |
  Users notified (DHOs, Program Manager)
       |
  Incident report completed within 24 hours (P1/P2)
```

### 14.4 Escalation Contacts

| Escalation Level | Contact | When |
|-----------------|---------|------|
| Level 1 | Helpdesk (phone + email) | User-reported issues; routine questions |
| Level 2 | IT Lead + NIC Engineer | Infrastructure issues; P2/P3 incidents |
| Level 3 | Dev Lead | Application defects; root cause analysis |
| Level 4 | Program Manager / DHO | P1 incidents; patient data concerns; 108 integration failure |
| Level 5 | Department of Health IT Director | Prolonged P1 outage (> 4 hours); data breach |

---

## 15. Ongoing Release Management

### 15.1 Release Cadence (Post Go-Live)

| Release Type | Frequency | Content |
|-------------|-----------|---------|
| **Patch release** | As needed (within 48 hours for P1/P2 fixes) | Bug fixes only; no new features |
| **Minor release** | Monthly | New features, enhancements, non-critical fixes |
| **Major release** | Quarterly or on Phase milestones | Significant new capabilities (e.g., Phase 2 feature set) |

### 15.2 Change Management Process

All changes to the Production environment — code, configuration, database, or infrastructure — follow this process:

1. **Change Request:** Raised by Program Management or Dev Lead; describes the change, reason, risk, and rollback plan
2. **Review:** IT Lead + Dev Lead review; QA estimates test effort
3. **Approval:** IT Lead approves for infrastructure changes; Program Manager approves for feature releases
4. **Testing:** Change tested in QA / UAT as appropriate
5. **Scheduling:** Change scheduled for the next available maintenance window (12 AM – 4 AM) for any change that requires downtime; zero-downtime deployments (rolling restart) may occur during low-usage hours (8 PM – 10 PM)
6. **Deployment:** Executed per deployment procedure (Section 6.3)
7. **Verification:** Post-deployment smoke tests and checklist
8. **Communication:** Release notes distributed to DHOs and System Admins

### 15.3 Hotfix Process

For P1/P2 incidents that require an emergency code fix:

1. Dev Lead creates a hotfix branch from the current production tag
2. Fix is applied and reviewed by a second developer
3. QA Lead performs targeted regression test on the affected area only (not full regression)
4. IT Lead approves emergency deployment
5. Deployment executed at the earliest available window (can be outside normal maintenance window for P1)
6. Post-deployment smoke tests run
7. Full release notes and incident report prepared within 24 hours

### 15.4 Data Backup and Retention

| Item | Schedule | Retention | Test |
|------|----------|-----------|------|
| Database full backup | Daily at 1:00 AM IST | 90 days (recent) + 12 monthly snapshots | Restore tested quarterly |
| Database incremental backup | Every 6 hours | 7 days | — |
| Object storage (attachments, PDFs) | Replicated continuously to secondary storage | 10 years (per MoHFW) | Verified annually |
| Audit log archive | Monthly archival to long-term storage | 10 years | Verified annually |

---

## 16. Contacts and Responsibilities

### Deployment Team

| Role | Responsibility | Name | Contact |
|------|---------------|------|---------|
| **Release Manager** | Overall deployment coordination; go/no-go decision | [To be assigned] | [TBD] |
| **IT Lead** | Deployment execution; monitoring; incident response | [To be assigned — NIC/IT Dept] | [TBD] |
| **NIC Engineer** | Server operations; Docker deployment; database backups | [To be assigned — NIC] | [TBD] |
| **Dev Lead** | Application deployment; migration execution; technical troubleshooting | [To be assigned] | [TBD] |
| **QA Lead** | Smoke tests; post-deployment verification | [To be assigned] | [TBD] |
| **Program Manager** | Stakeholder communication; go-live announcement | [To be assigned — Health Dept] | [TBD] |

### Operational Contacts (Post Go-Live)

| Role | Responsibility | Contact |
|------|---------------|---------|
| **Helpdesk** | First point of contact for field staff | [Phone + Email — TBD] |
| **DHO Nalgonda** | District-level coordination for Stage 1 pilot | [TBD] |
| **DHO Vikarabad** | District-level coordination for Stage 2 expansion | [TBD] |
| **SMS Gateway Support** | SMS delivery issues | [Provider support contact — TBD] |
| **GVK EMRI (108) Technical** | 108 API issues | [TBD] |
| **eSanjeevani Support** | Teleconsultation integration issues | [TBD] |

---

## 17. Appendix: Deployment Runbook

This runbook provides the command-level reference for NIC Engineers executing the deployment. Commands are illustrative; actual commands depend on the NIC MeghRaj environment and container platform.

### A. Pre-Deployment: Take DB Backup

```bash
# Connect to DB server via NIC VPN
# Run database backup (PostgreSQL example)
pg_dump -h <db_host> -U <db_user> -d dhrs_prod \
  -F c -f /backups/dhrs_prod_pre_deploy_$(date +%Y%m%d_%H%M%S).dump

# Verify backup file size is non-zero
ls -lh /backups/dhrs_prod_pre_deploy_*.dump
```

### B. Pull New Docker Image

```bash
# Authenticate to container registry
docker login <nic_registry_url>

# Pull the release image
docker pull <nic_registry_url>/dhrs:1.0.0

# Verify image is present
docker images | grep dhrs
```

### C. Run Database Migrations

```bash
# Using Flyway (example)
flyway -url=jdbc:postgresql://<db_host>:5432/dhrs_prod \
       -user=<db_user> \
       -password=<db_password> \
       -locations=filesystem:/migrations \
       migrate

# Verify migration status
flyway info | grep -E "Success|Pending"
```

### D. Rolling Container Deployment

```bash
# Deploy to App Server 1 (replace container; preserve named volume for config)
docker stop dhrs_app_1
docker rm dhrs_app_1
docker run -d --name dhrs_app_1 \
  --env-file /etc/dhrs/prod.env \
  -p 8080:8080 \
  <nic_registry_url>/dhrs:1.0.0

# Wait for health check to pass
sleep 15
curl -f http://localhost:8080/health || echo "HEALTH CHECK FAILED"

# If health check passes, deploy to App Server 2
docker stop dhrs_app_2
docker rm dhrs_app_2
docker run -d --name dhrs_app_2 \
  --env-file /etc/dhrs/prod.env \
  -p 8081:8080 \
  <nic_registry_url>/dhrs:1.0.0

sleep 15
curl -f http://localhost:8081/health || echo "HEALTH CHECK FAILED"
```

### E. Rollback: Restore Database and Previous Image

```bash
# Stop current containers
docker stop dhrs_app_1 dhrs_app_2

# Restore database from pre-deployment backup
pg_restore -h <db_host> -U <db_user> -d dhrs_prod \
  -c /backups/dhrs_prod_pre_deploy_<TIMESTAMP>.dump

# Pull and run the previous image version
docker run -d --name dhrs_app_1 \
  --env-file /etc/dhrs/prod.env \
  -p 8080:8080 \
  <nic_registry_url>/dhrs:<PREVIOUS_VERSION>

docker run -d --name dhrs_app_2 \
  --env-file /etc/dhrs/prod.env \
  -p 8081:8080 \
  <nic_registry_url>/dhrs:<PREVIOUS_VERSION>

# Verify health
curl -f http://localhost:8080/health
curl -f http://localhost:8081/health
```

### F. Smoke Test Script

```bash
#!/bin/bash
BASE_URL="https://<dhrs_prod_url>"

echo "== DHRS Smoke Tests =="

# S1: Login page loads
STATUS=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/login)
[ "$STATUS" == "200" ] && echo "S1 PASS: Login page" || echo "S1 FAIL: Login page ($STATUS)"

# S10: Health endpoint
HEALTH=$(curl -s $BASE_URL/health)
echo $HEALTH | grep -q '"status":"ok"' && echo "S10 PASS: Health endpoint" || echo "S10 FAIL: Health endpoint ($HEALTH)"

echo "== Manual checks required for S2–S9 =="
echo "Please complete the remaining smoke tests per the deployment checklist."
```

---

*End of Document*

---

*This Deployment and Release Document is prepared for the Department of Health, Medical and Family Welfare, Government of Telangana, and NIC Telangana. All infrastructure specifications, contact details, and timeline references marked [TBD] must be confirmed with the relevant teams before the deployment window is scheduled.*
