# Technical Design Document (TDD)
## Digital Hospital Referral System (DHRS)
### Department of Health, Medical and Family Welfare, Telangana

---

**Document Version:** 1.0
**Date:** June 30, 2026
**Status:** Draft for Technical Review
**Prepared For:** Development Team / NIC Telangana
**Based On:** BRD v1.2 — Digital Hospital Referral System

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-06-30 | Architecture Team | Initial draft |

---

## Table of Contents

1. [Document Purpose](#1-document-purpose)
2. [Technology Stack](#2-technology-stack)
3. [System Architecture](#3-system-architecture)
4. [Frontend Architecture](#4-frontend-architecture)
5. [Backend Architecture](#5-backend-architecture)
6. [Database Schema](#6-database-schema)
7. [API Design](#7-api-design)
8. [Authentication and Session Design](#8-authentication-and-session-design)
9. [Offline / PWA Architecture](#9-offline--pwa-architecture)
10. [Facility Finder — Recommendation Engine Design](#10-facility-finder--recommendation-engine-design)
11. [SMS Integration Design](#11-sms-integration-design)
12. [108 Ambulance API Integration Design](#12-108-ambulance-api-integration-design)
13. [eSanjeevani Integration Design](#13-esanjeevani-integration-design)
14. [Notification and Escalation Engine Design](#14-notification-and-escalation-engine-design)
15. [PDF Generation Design](#15-pdf-generation-design)
16. [File Attachment Design](#16-file-attachment-design)
17. [Analytics and Reporting Design](#17-analytics-and-reporting-design)
18. [Security Design](#18-security-design)
19. [Performance Design](#19-performance-design)
20. [Error Handling Strategy](#20-error-handling-strategy)
21. [Logging and Audit Design](#21-logging-and-audit-design)
22. [Internationalisation (i18n) Design](#22-internationalisation-i18n-design)
23. [FHIR R4 Compliance Layer](#23-fhir-r4-compliance-layer)
24. [Development Guidelines](#24-development-guidelines)
25. [Appendix A: Entity-Relationship Diagram](#25-appendix-a-entity-relationship-diagram)
26. [Appendix B: Referral State Machine](#26-appendix-b-referral-state-machine)
27. [Appendix C: Environment Variable Reference](#27-appendix-c-environment-variable-reference)

---

## 1. Document Purpose

This Technical Design Document defines the architecture, technology choices, data models, API contracts, and implementation patterns for the Digital Hospital Referral System (DHRS). It is the primary reference for the development team during Phase 1 implementation.

**This document answers:**
- What technology will be used and why
- How the system is structured (components, layers, dependencies)
- What the database looks like (tables, columns, indexes, constraints)
- What APIs exist and what they do (request/response shapes)
- How authentication, offline support, recommendations, integrations, and notifications work
- How security, performance, and compliance requirements are met technically

**Assumptions:**
- Phase 1 only — Phase 2 features (ABHA, Employee ID auth, Aadhaar eKYC) are out of scope
- Government-only hosting on NIC MeghRaj
- No native mobile app — responsive web only
- PostgreSQL is the approved database for NIC MeghRaj deployments

---

## 2. Technology Stack

### 2.1 Stack Summary

| Layer | Technology | Version | Justification |
|-------|------------|---------|--------------|
| **Frontend** | React | 18.x | Component-based UI; strong ecosystem; PWA support via Workbox; good i18n libraries |
| **Frontend build** | Vite | 5.x | Fast build; native ESM; good PWA plugin support |
| **UI Component library** | shadcn/ui + Tailwind CSS | Latest | Accessible, unstyled-first components; easy Telugu font and RTL customization |
| **State management** | Zustand | 4.x | Lightweight; simpler than Redux for this use case; works well with offline queue |
| **Offline / PWA** | Workbox (via vite-plugin-pwa) | 7.x | Service worker generation; background sync for offline referral queue |
| **i18n** | react-i18next | 14.x | Well-maintained; lazy loads translation files; supports Telugu Unicode |
| **Backend** | Node.js + Express | Node 20 LTS / Express 4.x | NIC MeghRaj supports Node; large ecosystem for REST APIs; good FHIR library support |
| **ORM** | Prisma | 5.x | Type-safe schema; auto-generates migration files; good PostgreSQL support |
| **Database** | PostgreSQL | 16.x | NIC-approved; strong Unicode (UTF-8) support for Telugu; mature, reliable |
| **Job queue** | BullMQ (Redis-backed) | 5.x | Async jobs: OTP cleanup, escalation timers, SMS retries, PDF generation |
| **Cache / Queue backend** | Redis | 7.x | BullMQ dependency; also used for OTP storage (short TTL), session blacklist |
| **PDF generation** | Puppeteer (headless Chrome) | 22.x | Renders HTML/CSS to PDF; supports Telugu Unicode fonts natively |
| **File storage** | AWS S3-compatible API | — | NIC object storage exposes S3-compatible API |
| **Container** | Docker | 24.x | Consistent deployment; matches Deployment and Release Document |
| **Reverse proxy** | Nginx | 1.26.x | TLS termination; static asset serving; proxy to Node app |
| **Process manager** | PM2 (inside container) | 5.x | Node process management; auto-restart on crash |
| **Testing** | Vitest (frontend) + Jest + Supertest (backend) | Latest | Unit and integration tests |
| **API documentation** | OpenAPI 3.1 (Swagger) | — | Auto-generated from route definitions |

### 2.2 Why Node.js (Not Java/Python)?

- NIC MeghRaj supports Node.js containers without additional licensing
- The team building DHRS has Node.js expertise
- Node's async I/O handles the referral system's high-concurrency, I/O-bound workload (DB reads, SMS API calls, notification dispatches) efficiently
- Strong FHIR R4 library support (`@medplum/fhirtypes`, `fhir-kit-client`)

> If the implementing team has stronger Python/Django or Java/Spring expertise, the backend can be re-implemented in those stacks. The API contracts, database schema, and architecture patterns in this document remain valid regardless of backend language.

---

## 3. System Architecture

### 3.1 High-Level Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                        Healthcare Staff (Browser)                      │
│           React SPA + Service Worker (PWA / Offline support)           │
└──────────────────────────────┬─────────────────────────────────────────┘
                               │ HTTPS / TLS 1.3
                               ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        NIC MeghRaj Cloud                               │
│                                                                        │
│  ┌─────────────┐      ┌─────────────────────────────────────────────┐  │
│  │  Nginx      │      │  Node.js / Express API (Docker × 2)        │  │
│  │  (TLS,      │─────▶│                                             │  │
│  │   static    │      │  ┌──────────────┐  ┌─────────────────────┐ │  │
│  │   assets,   │      │  │  REST API    │  │  Background Jobs    │ │  │
│  │   reverse   │      │  │  Routes      │  │  (BullMQ workers)   │ │  │
│  │   proxy)    │      │  │              │  │  - OTP expiry       │ │  │
│  └─────────────┘      │  │  Services    │  │  - Escalation timer │ │  │
│                       │  │  (business   │  │  - SMS retry        │ │  │
│                       │  │   logic)     │  │  - PDF generation   │ │  │
│                       │  └──────┬───────┘  └────────┬────────────┘ │  │
│                       └─────────┼───────────────────┼──────────────┘  │
│                                 │                   │                  │
│              ┌──────────────────┼───────────────────┤                  │
│              ▼                  ▼                   ▼                  │
│  ┌──────────────────┐  ┌───────────────┐  ┌──────────────────────┐    │
│  │  PostgreSQL 16   │  │  Redis 7      │  │  Object Storage      │    │
│  │  (Primary +      │  │  (OTP store,  │  │  (Attachments, PDFs, │    │
│  │   Replica)       │  │   BullMQ,     │  │   Import files)      │    │
│  │  AES-256 enc.    │  │   sessions)   │  └──────────────────────┘    │
│  └──────────────────┘  └───────────────┘                              │
└────────────────────────────────┬───────────────────────────────────────┘
                                 │ HTTPS (outbound only)
                    ┌────────────┼─────────────────┐
                    ▼            ▼                 ▼
             SMS Gateway    108 API          eSanjeevani
             (DLT/TRAI)    (GVK EMRI)       (NHA/MoHFW)
```

### 3.2 Layer Responsibilities

| Layer | Responsibility |
|-------|---------------|
| **Nginx** | TLS termination; HTTPS redirect; static React asset serving; reverse proxy to Node on port 3000; rate limiting on login endpoint |
| **React SPA** | UI rendering; form state; Facility Finder UI; i18n; offline form queuing via Service Worker; background sync |
| **Service Worker** | Cache static assets; intercept referral form submissions; queue to IndexedDB when offline; background sync on reconnect |
| **Express API** | HTTP routing; request validation; JWT verification; delegating to service layer |
| **Service Layer** | Business logic: facility ranking, OTP generation/verification, referral lifecycle, SMS triggering, escalation rules |
| **BullMQ Workers** | Async tasks: OTP TTL enforcement, escalation timer scheduling, SMS delivery retry, PDF generation, facility import processing |
| **Prisma ORM** | Database access; type-safe queries; schema migrations |
| **PostgreSQL** | Persistent data storage; transactional integrity; full-text search on facility names |
| **Redis** | OTP storage (5-minute TTL, rate limit counter); BullMQ job queues; JWT blocklist (for logout) |
| **Object Storage** | Referral attachments (images, PDFs); generated referral PDF exports; bulk import files |

---

## 4. Frontend Architecture

### 4.1 Project Structure

```
dhrs-frontend/
├── public/
│   ├── manifest.json          # PWA manifest
│   └── icons/                 # App icons for PWA install
├── src/
│   ├── main.tsx               # Entry point
│   ├── App.tsx                # Router root
│   ├── i18n/
│   │   ├── en/                # English translations (JSON)
│   │   └── te/                # Telugu translations (JSON)
│   ├── pages/
│   │   ├── Login.tsx
│   │   ├── FacilityFinder.tsx
│   │   ├── PatientRegistration.tsx
│   │   ├── ReferralCreate.tsx
│   │   ├── ReferralDetail.tsx
│   │   ├── MyReferrals.tsx
│   │   ├── IncomingReferrals.tsx
│   │   ├── FacilityStatus.tsx      # FDA bed update
│   │   ├── FacilityImport.tsx      # Bulk import
│   │   ├── Analytics/
│   │   │   ├── DoctorDashboard.tsx
│   │   │   ├── DhoDashboard.tsx
│   │   │   └── StateDashboard.tsx
│   │   └── Admin/
│   │       ├── UserManagement.tsx
│   │       ├── FacilityRegistry.tsx
│   │       └── ConditionMapping.tsx
│   ├── components/            # Shared UI components
│   │   ├── FacilityCard.tsx
│   │   ├── ReferralStatusBadge.tsx
│   │   ├── BilingualSmsPreview.tsx
│   │   ├── UrgencySelector.tsx
│   │   └── ...
│   ├── stores/                # Zustand stores
│   │   ├── authStore.ts       # User session, role
│   │   ├── offlineQueue.ts    # Offline referral queue
│   │   └── notificationStore.ts
│   ├── hooks/                 # Custom React hooks
│   │   ├── useApi.ts
│   │   ├── useOffline.ts
│   │   └── useRoles.ts
│   ├── services/              # API call functions
│   │   ├── authService.ts
│   │   ├── facilityService.ts
│   │   ├── referralService.ts
│   │   └── ...
│   ├── sw/
│   │   └── backgroundSync.ts  # Service Worker background sync logic
│   └── utils/
│       ├── referralId.ts      # Client-side referral ID generation
│       ├── roleGuard.ts       # Route protection by role
│       └── dateUtils.ts
├── vite.config.ts
└── tailwind.config.ts
```

### 4.2 Routing and Role Guards

All routes are protected by role. Unauthenticated users are redirected to `/login`.

```
/login                     → Public
/find-facility             → medical_officer, anm_asha
/patient/register          → medical_officer, anm_asha
/patient/:id               → medical_officer, anm_asha, specialist, counter_staff
/referral/create           → medical_officer, anm_asha
/referral/:id              → All authenticated
/my-referrals              → medical_officer, anm_asha
/incoming-referrals        → specialist, medical_superintendent
/referral-lookup           → counter_staff
/facility-status           → facility_data_admin
/facility-import           → facility_data_admin, state_admin
/analytics/doctor          → medical_officer
/analytics/district        → district_health_officer, district_admin
/analytics/state           → state_admin
/admin/users               → state_admin, district_admin
/admin/facilities          → state_admin
/admin/condition-mapping   → state_admin
```

### 4.3 Responsive Design

- **Breakpoints:** Mobile-first (360 px minimum); tablet (768 px); desktop (1024 px+)
- **Touch targets:** All interactive elements minimum 44 × 44 px (per GIGW v2.0)
- **Forms:** No horizontal scroll on 360 px screens; inputs stack vertically on mobile
- **Tables:** Horizontal scroll on mobile within a contained scroll region (not page-level)
- **Font:** Noto Sans (Latin) + Noto Sans Telugu for bilingual text; both available via Google Fonts CDN or self-hosted

### 4.4 State Management

**Zustand stores:**

```typescript
// authStore.ts
interface AuthState {
  user: { id: string; name: string; role: Role; facilityId: string } | null;
  token: string | null;
  login: (token: string, user: User) => void;
  logout: () => void;
}

// offlineQueue.ts
interface OfflineQueueState {
  queue: OfflineReferral[];       // referrals awaiting submission
  addToQueue: (r: OfflineReferral) => void;
  removeFromQueue: (clientId: string) => void;
  flushQueue: () => Promise<void>; // called on reconnect
}
```

---

## 5. Backend Architecture

### 5.1 Project Structure

```
dhrs-backend/
├── src/
│   ├── server.ts              # Express app setup
│   ├── routes/
│   │   ├── auth.routes.ts
│   │   ├── facility.routes.ts
│   │   ├── patient.routes.ts
│   │   ├── referral.routes.ts
│   │   ├── sms.routes.ts
│   │   ├── ambulance.routes.ts
│   │   ├── teleconsult.routes.ts
│   │   ├── analytics.routes.ts
│   │   ├── admin.routes.ts
│   │   └── fhir.routes.ts
│   ├── controllers/           # Request/response handling
│   ├── services/              # Business logic
│   │   ├── auth.service.ts
│   │   ├── facility.service.ts
│   │   ├── facilityFinder.service.ts
│   │   ├── referral.service.ts
│   │   ├── sms.service.ts
│   │   ├── ambulance.service.ts
│   │   ├── escalation.service.ts
│   │   ├── pdf.service.ts
│   │   ├── import.service.ts
│   │   └── analytics.service.ts
│   ├── workers/               # BullMQ job processors
│   │   ├── escalation.worker.ts
│   │   ├── sms.worker.ts
│   │   └── pdf.worker.ts
│   ├── middleware/
│   │   ├── authenticate.ts    # JWT verification
│   │   ├── authorize.ts       # Role-based access
│   │   ├── auditLog.ts        # Audit trail middleware
│   │   ├── validate.ts        # Zod schema validation
│   │   └── rateLimiter.ts
│   ├── lib/
│   │   ├── prisma.ts          # Prisma client singleton
│   │   ├── redis.ts           # Redis client
│   │   ├── queue.ts           # BullMQ queue definitions
│   │   ├── storage.ts         # S3-compatible object storage client
│   │   └── logger.ts          # Structured logger (pino)
│   └── types/
│       ├── roles.ts
│       └── api.ts
├── prisma/
│   ├── schema.prisma          # Database schema
│   └── migrations/            # Auto-generated migration files
├── tests/
│   ├── unit/
│   └── integration/
└── Dockerfile
```

### 5.2 Request Lifecycle

```
HTTP Request
    │
    ▼
Nginx (TLS termination, rate limiting)
    │
    ▼
Express Router
    │
    ├── rateLimiter middleware (IP-level)
    ├── authenticate middleware (JWT verification)
    ├── authorize middleware (role check)
    ├── validate middleware (Zod schema)
    │
    ▼
Controller (thin — delegates immediately)
    │
    ▼
Service (business logic)
    │
    ├── Prisma ORM → PostgreSQL
    ├── Redis (OTP, cache)
    ├── BullMQ (enqueue async jobs)
    └── External APIs (SMS, 108, eSanjeevani)
    │
    ▼
Controller (format response)
    │
    ├── auditLog middleware (log action after response)
    │
    ▼
HTTP Response (JSON)
```

### 5.3 Validation

All incoming request bodies are validated using **Zod schemas** before reaching the controller. Invalid requests return HTTP 400 with a structured error response listing all validation failures.

```typescript
// Example: Referral creation schema
const createReferralSchema = z.object({
  patientId: z.string().uuid(),
  receivingFacilityId: z.string().uuid(),
  chiefComplaint: z.string().min(5).max(500),
  clinicalFindings: z.string().max(2000).optional(),
  provisionalDiagnosisCode: z.string().max(20),  // ICD-10 code
  reasonForReferral: z.string().min(10).max(1000),
  urgency: z.enum(['ROUTINE', 'URGENT', 'EMERGENCY']),
  teleconsultSessionId: z.string().uuid().optional(),
});
```

---

## 6. Database Schema

### 6.1 Prisma Schema

```prisma
// prisma/schema.prisma

generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

// ─────────────────────────────────────
// ENUMS
// ─────────────────────────────────────

enum Role {
  ANM_ASHA
  MEDICAL_OFFICER
  SPECIALIST
  COUNTER_STAFF
  FACILITY_DATA_ADMIN
  MEDICAL_SUPERINTENDENT
  DISTRICT_HEALTH_OFFICER
  DISTRICT_ADMIN
  STATE_ADMIN
}

enum FacilityTier {
  SUB_CENTER      // Level 1
  PHC             // Level 2
  CHC             // Level 3
  AREA_HOSPITAL   // Level 4
  DISTRICT_HOSPITAL // Level 5
  TEACHING_HOSPITAL // Level 6
}

enum ReferralUrgency {
  ROUTINE
  URGENT
  EMERGENCY
}

enum ReferralStatus {
  CREATED
  ACKNOWLEDGED
  ACCEPTED
  DEFERRED
  REDIRECTED
  PATIENT_ARRIVED
  OUTCOME_RECORDED
}

enum OutcomeType {
  TREATED_AND_DISCHARGED
  ADMITTED
  REFERRED_FURTHER
  DECEASED
}

enum SmsStatus {
  SENT
  FAILED
  VERBAL
}

enum AmbulanceStatus {
  REQUESTED
  DISPATCHED
  EN_ROUTE
  ARRIVED
  FAILED
}

enum ImportStatus {
  PENDING
  PROCESSING
  COMPLETED
  FAILED
}

enum Sex {
  MALE
  FEMALE
  OTHER
}

// ─────────────────────────────────────
// USERS
// ─────────────────────────────────────

model User {
  id               String    @id @default(uuid())
  name             String    @db.VarChar(200)
  mobileHash       String    @unique @db.VarChar(64)  // SHA-256 of mobile number
  mobileLastFour   String    @db.VarChar(4)           // For display only
  role             Role
  facilityId       String?                            // Null for STATE_ADMIN
  facility         Facility? @relation(fields: [facilityId], references: [id])
  isActive         Boolean   @default(true)
  createdById      String?
  createdBy        User?     @relation("CreatedBy", fields: [createdById], references: [id])
  createdUsers     User[]    @relation("CreatedBy")
  createdAt        DateTime  @default(now())
  updatedAt        DateTime  @updatedAt

  referralsCreated     Referral[]         @relation("ReferralCreatedBy")
  outcomesRecorded     ReferralOutcome[]
  smsTriggered         SmsLog[]
  facilityUpdates      FacilityAvailability[]
  auditLogs            AuditLog[]
  ambulanceRequests    AmbulanceRequest[]
  teleconsultSessions  TeleconsultSession[]
  imports              ImportLog[]

  @@index([mobileHash])
  @@index([facilityId])
  @@index([role])
}

// ─────────────────────────────────────
// FACILITIES
// ─────────────────────────────────────

model Facility {
  id                String       @id @default(uuid())
  code              String       @unique @db.VarChar(30) // e.g. PHC-NLG-MIRYA
  name              String       @db.VarChar(300)
  tier              FacilityTier
  district          String       @db.VarChar(100)
  mandal            String       @db.VarChar(100)
  address           String       @db.Text
  gpsLat            Decimal      @db.Decimal(10, 7)
  gpsLng            Decimal      @db.Decimal(10, 7)
  contactNumber     String       @db.VarChar(15)
  emergencyContact  String?      @db.VarChar(15)
  totalBeds         Int          @default(0)
  isActive          Boolean      @default(true)
  createdAt         DateTime     @default(now())
  updatedAt         DateTime     @updatedAt

  users                User[]
  specialties          FacilitySpecialty[]
  availability         FacilityAvailability[]
  referralsFrom        Referral[]        @relation("ReferringFacility")
  referralsTo          Referral[]        @relation("ReceivingFacility")

  @@index([district])
  @@index([tier])
  @@index([isActive])
  // Spatial index handled separately via PostGIS if available,
  // or via computed columns for bounding-box pre-filter
}

model Specialty {
  id          String              @id @default(uuid())
  code        String              @unique @db.VarChar(30) // e.g. OBG, ORTHO
  name        String              @db.VarChar(100)
  isActive    Boolean             @default(true)

  facilitySpecialties FacilitySpecialty[]
  conditionMappings   ConditionSpecialtyMap[]
}

model FacilitySpecialty {
  id                    String    @id @default(uuid())
  facilityId            String
  facility              Facility  @relation(fields: [facilityId], references: [id])
  specialtyId           String
  specialty             Specialty @relation(fields: [specialtyId], references: [id])
  isActive              Boolean   @default(true)
  unavailableReason     String?   @db.VarChar(500)
  expectedRestorationAt DateTime?
  updatedById           String?
  updatedAt             DateTime  @updatedAt

  @@unique([facilityId, specialtyId])
  @@index([facilityId])
  @@index([specialtyId, isActive])
}

model FacilityAvailability {
  id              String   @id @default(uuid())
  facilityId      String
  facility        Facility @relation(fields: [facilityId], references: [id])
  totalBeds       Int
  occupiedBeds    Int
  availableBeds   Int                              // Computed: total - occupied
  updatedById     String
  updatedBy       User     @relation(fields: [updatedById], references: [id])
  updatedAt       DateTime @default(now())

  @@index([facilityId])
  @@index([updatedAt])
}

// ─────────────────────────────────────
// CONDITION → SPECIALTY MAPPING
// ─────────────────────────────────────

model ConditionSpecialtyMap {
  id              String    @id @default(uuid())
  conditionLabel  String    @db.VarChar(200)     // Display label for search
  icd10Range      String?   @db.VarChar(100)     // Optional ICD-10 hint
  specialtyId     String
  specialty       Specialty @relation(fields: [specialtyId], references: [id])
  priority        Int       @default(1)           // 1 = primary specialty
  isActive        Boolean   @default(true)
  createdAt       DateTime  @default(now())
  updatedAt       DateTime  @updatedAt

  @@index([isActive])
  // Full-text search index on conditionLabel
  @@index([conditionLabel])
}

// ─────────────────────────────────────
// PATIENTS
// ─────────────────────────────────────

model Patient {
  id              String    @id @default(uuid())
  name            String    @db.VarChar(200)
  dateOfBirth     DateTime? @db.Date
  age             Int?                             // Used when DOB is not known
  sex             Sex
  village         String    @db.VarChar(100)
  mandal          String    @db.VarChar(100)
  district        String    @db.VarChar(100)
  mobileHash      String    @db.VarChar(64)        // SHA-256 of mobile
  mobileLastFour  String    @db.VarChar(4)
  aadhaarMasked   String?   @db.VarChar(20)        // Stored as "XXXX XXXX 1234"
  abhaId          String?   @db.VarChar(30)
  createdAt       DateTime  @default(now())
  updatedAt       DateTime  @updatedAt

  referrals       Referral[]

  @@index([mobileHash])
}

// ─────────────────────────────────────
// REFERRALS
// ─────────────────────────────────────

model Referral {
  id                  String          @id @default(uuid())
  referralCode        String          @unique @db.VarChar(40)
  // Format: TS-{FACILITY_CODE}-{YEAR}-{SEQUENCE}
  // e.g. TS-PHC-NLG-2026-00012345
  // Generated server-side on submission;
  // client generates a temp UUID when offline (replaced on sync)

  patientId           String
  patient             Patient         @relation(fields: [patientId], references: [id])
  referringFacilityId String
  referringFacility   Facility        @relation("ReferringFacility", fields: [referringFacilityId], references: [id])
  receivingFacilityId String
  receivingFacility   Facility        @relation("ReceivingFacility", fields: [receivingFacilityId], references: [id])
  createdById         String
  createdBy           User            @relation("ReferralCreatedBy", fields: [createdById], references: [id])

  chiefComplaint      String          @db.Text
  clinicalFindings    String?         @db.Text
  provisionalDiagnosisCode String?   @db.VarChar(20)   // ICD-10 code
  reasonForReferral   String          @db.Text
  urgency             ReferralUrgency
  status              ReferralStatus  @default(CREATED)

  teleconsultSessionId String?
  teleconsultSession   TeleconsultSession? @relation(fields: [teleconsultSessionId], references: [id])

  pdfPath             String?         @db.VarChar(500)  // Object storage path
  clientGeneratedId   String?         @db.VarChar(36)   // Temp UUID from offline client

  createdAt           DateTime        @default(now())
  updatedAt           DateTime        @updatedAt

  statusLogs          ReferralStatusLog[]
  outcome             ReferralOutcome?
  smsLogs             SmsLog[]
  attachments         ReferralAttachment[]
  ambulanceRequest    AmbulanceRequest?

  @@index([patientId])
  @@index([referringFacilityId])
  @@index([receivingFacilityId])
  @@index([status])
  @@index([urgency])
  @@index([createdAt])
  @@index([createdById])
}

model ReferralStatusLog {
  id          String         @id @default(uuid())
  referralId  String
  referral    Referral       @relation(fields: [referralId], references: [id])
  status      ReferralStatus
  changedById String?
  reason      String?        @db.VarChar(500)  // For DEFERRED/REDIRECTED
  altFacilityId String?                         // For DEFERRED/REDIRECTED
  changedAt   DateTime       @default(now())

  @@index([referralId])
  @@index([changedAt])
}

model ReferralOutcome {
  id                String      @id @default(uuid())
  referralId        String      @unique
  referral          Referral    @relation(fields: [referralId], references: [id])
  confirmedDiagnosis String?    @db.VarChar(500)
  treatmentSummary  String?     @db.Text
  outcomeType       OutcomeType
  recordedById      String
  recordedBy        User        @relation(fields: [recordedById], references: [id])
  recordedAt        DateTime    @default(now())
}

model ReferralAttachment {
  id          String   @id @default(uuid())
  referralId  String
  referral    Referral @relation(fields: [referralId], references: [id])
  fileName    String   @db.VarChar(255)
  filePath    String   @db.VarChar(500)  // Object storage path
  fileSizeKb  Int
  mimeType    String   @db.VarChar(100)
  uploadedAt  DateTime @default(now())

  @@index([referralId])
}

// ─────────────────────────────────────
// SMS LOGS
// ─────────────────────────────────────

model SmsLog {
  id                String    @id @default(uuid())
  referralId        String
  referral          Referral  @relation(fields: [referralId], references: [id])
  triggeredById     String
  triggeredBy       User      @relation(fields: [triggeredById], references: [id])
  recipientMasked   String    @db.VarChar(15)   // e.g. XXXXXX7890
  messageText       String    @db.Text
  status            SmsStatus
  gatewayMessageId  String?   @db.VarChar(100)
  failureReason     String?   @db.VarChar(300)
  sentAt            DateTime  @default(now())

  @@index([referralId])
  @@index([sentAt])
}

// ─────────────────────────────────────
// AMBULANCE REQUESTS
// ─────────────────────────────────────

model AmbulanceRequest {
  id              String          @id @default(uuid())
  referralId      String          @unique
  referral        Referral        @relation(fields: [referralId], references: [id])
  requestedById   String
  requestedBy     User            @relation(fields: [requestedById], references: [id])
  status          AmbulanceStatus @default(REQUESTED)
  apiResponse     Json?           // Raw API response from GVK EMRI
  requestedAt     DateTime        @default(now())
  dispatchedAt    DateTime?
  arrivedAt       DateTime?

  @@index([referralId])
}

// ─────────────────────────────────────
// TELECONSULTATION SESSIONS
// ─────────────────────────────────────

model TeleconsultSession {
  id              String    @id @default(uuid())
  initiatedById   String
  initiatedBy     User      @relation(fields: [initiatedById], references: [id])
  patientId       String?
  sessionUrl      String?   @db.VarChar(500)
  outcome         String?   @db.VarChar(50)  // 'REFERRED' | 'RESOLVED'
  outcomeNotes    String?   @db.Text
  startedAt       DateTime  @default(now())
  endedAt         DateTime?

  referral        Referral[]

  @@index([initiatedById])
}

// ─────────────────────────────────────
// IMPORT LOGS
// ─────────────────────────────────────

model ImportLog {
  id            String       @id @default(uuid())
  importType    String       @db.VarChar(50)   // 'FACILITY' | 'SPECIALTY' | 'CONDITION_MAP' | 'USER'
  fileName      String       @db.VarChar(255)
  filePath      String       @db.VarChar(500)
  importedById  String
  importedBy    User         @relation(fields: [importedById], references: [id])
  status        ImportStatus @default(PENDING)
  totalRows     Int          @default(0)
  importedRows  Int          @default(0)
  errorRows     Int          @default(0)
  errorSummary  Json?        // Array of {row, field, message}
  importedAt    DateTime     @default(now())
  completedAt   DateTime?

  @@index([importedAt])
}

// ─────────────────────────────────────
// AUDIT LOG
// ─────────────────────────────────────

model AuditLog {
  id          String   @id @default(uuid())
  userId      String?
  user        User?    @relation(fields: [userId], references: [id])
  action      String   @db.VarChar(100)  // e.g. 'referral_created'
  entityType  String?  @db.VarChar(50)   // e.g. 'Referral'
  entityId    String?  @db.VarChar(36)
  metadata    Json?    // Additional context
  ipAddress   String   @db.VarChar(45)   // IPv4 or IPv6
  userAgent   String?  @db.VarChar(500)
  createdAt   DateTime @default(now())

  @@index([userId])
  @@index([action])
  @@index([createdAt])
  @@index([entityType, entityId])
}

// ─────────────────────────────────────
// REFERRAL SEQUENCE (for Referral Code generation)
// ─────────────────────────────────────

model ReferralSequence {
  facilityCode  String  @id @db.VarChar(30)
  year          Int
  lastSequence  Int     @default(0)

  @@unique([facilityCode, year])
}
```

### 6.2 Key Database Design Decisions

| Decision | Rationale |
|----------|-----------|
| Mobile numbers stored as SHA-256 hash | PII protection — the raw mobile number is never persisted; lookup is by hash comparison |
| Aadhaar stored only in masked form | DPDPA + Aadhaar Act compliance; `XXXX XXXX 1234` pattern; last 4 digits only |
| `availableBeds` stored (not computed) | Enables fast indexed queries for the Facility Finder without real-time arithmetic on every search |
| `ReferralSequence` table for Referral Code | Atomic sequence increment per facility per year using `SELECT ... FOR UPDATE` to prevent duplicates |
| `clientGeneratedId` on Referral | Supports offline flow — client generates a UUID when offline; server replaces with the proper Referral Code on sync |
| JSON column for `ambulanceRequest.apiResponse` | GVK EMRI API response shape may change; storing raw JSON avoids schema migrations for API changes |
| Soft deletes (isActive flags, not DELETE) | Preserve referential integrity; audit trail remains intact |
| Separate `ReferralStatusLog` table | Full lifecycle history; supports analytics (time-to-acknowledgement, time-to-arrival) |

### 6.3 Indexes for Facility Finder Performance

The Facility Finder is the most query-intensive operation. Key indexes:

```sql
-- Fast lookup of active facilities by tier and district
CREATE INDEX idx_facility_tier_district_active
  ON "Facility" (tier, district, "isActive");

-- Fast lookup of active specialties for a facility
CREATE INDEX idx_facility_specialty_active
  ON "FacilitySpecialty" ("facilityId", "specialtyId", "isActive");

-- Latest availability per facility (covering index)
CREATE INDEX idx_facility_availability_facility_updated
  ON "FacilityAvailability" ("facilityId", "updatedAt" DESC);

-- Full-text search on condition labels
CREATE INDEX idx_condition_label_fts
  ON "ConditionSpecialtyMap"
  USING gin(to_tsvector('english', "conditionLabel"));
```

---

## 7. API Design

### 7.1 API Conventions

- **Base path:** `/api/v1`
- **Auth:** Bearer JWT in `Authorization` header for all routes except `/auth/*`
- **Content-Type:** `application/json` for all requests and responses
- **Error format:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable description",
    "details": [{ "field": "urgency", "message": "Must be ROUTINE, URGENT, or EMERGENCY" }]
  }
}
```
- **Pagination:** Cursor-based for lists; query params `?cursor=<opaque>&limit=20`
- **Dates:** ISO 8601 UTC strings (`2026-06-30T08:30:00Z`)

### 7.2 Authentication Endpoints

```
POST /api/v1/auth/request-otp
Body: { "mobile": "9XXXXXXXXX" }
Response 200: { "message": "OTP sent", "expiresInSeconds": 300 }
Response 404: { "error": { "code": "MOBILE_NOT_REGISTERED" } }
Response 429: { "error": { "code": "OTP_RATE_LIMIT_EXCEEDED", "retryAfterSeconds": 1800 } }

POST /api/v1/auth/verify-otp
Body: { "mobile": "9XXXXXXXXX", "otp": "123456" }
Response 200: {
  "token": "<JWT>",
  "user": { "id": "...", "name": "Dr. Ramesh", "role": "MEDICAL_OFFICER",
            "facilityId": "...", "facilityName": "PHC Miryalaguda" }
}
Response 401: { "error": { "code": "INVALID_OTP" } }
Response 401: { "error": { "code": "OTP_EXPIRED" } }

POST /api/v1/auth/logout
Headers: Authorization: Bearer <token>
Response 200: { "message": "Logged out" }
// Adds token to Redis blocklist until its natural expiry
```

### 7.3 Facility Finder Endpoints

```
GET /api/v1/facilities/search
Query params:
  conditionId=<uuid>       required: ConditionSpecialtyMap ID
  patientMandal=<string>   required: patient's mandal (for distance calc)
  patientDistrict=<string> required: patient's district
Response 200: {
  "results": [
    {
      "facilityId": "...",
      "name": "CHC Tandur",
      "tier": "CHC",
      "distanceKm": 18.4,
      "address": "Main Road, Tandur",
      "contactNumber": "040-XXXXXXXX",
      "specialties": ["OBG", "General Medicine"],
      "availableBeds": 12,
      "bedDataUpdatedAt": "2026-06-30T08:30:00Z",
      "isBedDataStale": false     // true if > 12 hours old
    }
  ],
  "broadeningToNeighboringDistricts": false
}

GET /api/v1/facilities/search-by-name
Query: q=<string>
Response 200: { "results": [ { "facilityId", "name", "tier", "district", "address" } ] }

GET /api/v1/conditions
Response 200: { "conditions": [ { "id", "label", "specialtyCode" } ] }
// Used to populate the Facility Finder search dropdown
```

### 7.4 Patient Endpoints

```
POST /api/v1/patients
Body: { "name", "age", "sex", "village", "mandal", "district", "mobile",
        "aadhaarLastFour"?, "abhaId"? }
Response 201: { "patientId": "...", "name": "Ramaiah K" }

GET /api/v1/patients/lookup
Query: mobile=<last-four-digits>  (used to check existence; full mobile never in URL)
Body (POST alternative): { "mobile": "9XXXXXXXXX" }
Note: This is a POST to avoid mobile number in URL/logs
POST /api/v1/patients/lookup
Body: { "mobile": "9XXXXXXXXX" }
Response 200: { "found": true, "patient": { "patientId", "name", "age", "sex", "village", ... } }
Response 200: { "found": false }

GET /api/v1/patients/:patientId
Response 200: { patient object — Aadhaar masked }
```

### 7.5 Referral Endpoints

```
POST /api/v1/referrals
Body: {
  "patientId": "...",
  "receivingFacilityId": "...",
  "chiefComplaint": "...",
  "clinicalFindings": "...",
  "provisionalDiagnosisCode": "O09.9",
  "reasonForReferral": "...",
  "urgency": "ROUTINE",
  "teleconsultSessionId": "..."  // optional
}
Response 201: {
  "referralId": "...",
  "referralCode": "TS-PHC-NLG-2026-00012345",
  "status": "CREATED",
  "pdfUrl": "/api/v1/referrals/<id>/pdf"
}

GET /api/v1/referrals/:referralId
Response 200: { full referral detail with patient, facilities, status history }

GET /api/v1/referrals/by-code/:referralCode
// Used by counter staff (no auth required for lookup, but DOES require auth)
Response 200: { full referral detail }

GET /api/v1/referrals/my
// Returns referrals created by the authenticated user
Query: status?, limit?, cursor?
Response 200: { "referrals": [...], "nextCursor": "..." }

GET /api/v1/referrals/incoming
// Returns referrals for the authenticated user's facility (receiving)
Query: status?, urgency?, limit?, cursor?
Response 200: { "referrals": [...], "nextCursor": "..." }

PATCH /api/v1/referrals/:referralId/status
Body: {
  "action": "ACCEPT" | "DEFER" | "REDIRECT" | "MARK_ARRIVED",
  "reason": "...",           // required for DEFER/REDIRECT
  "altFacilityId": "..."    // required for DEFER/REDIRECT
}
Response 200: { "referralId", "status", "updatedAt" }

POST /api/v1/referrals/:referralId/outcome
Body: {
  "confirmedDiagnosis": "...",
  "treatmentSummary": "...",
  "outcomeType": "TREATED_AND_DISCHARGED"
}
Response 201: { "outcomeId": "..." }

POST /api/v1/referrals/:referralId/attachments
Content-Type: multipart/form-data
Body: file (max 10 MB, image or PDF)
Response 201: { "attachmentId": "...", "fileName": "...", "fileUrl": "..." }

GET /api/v1/referrals/:referralId/pdf
Response: application/pdf (stream)

// Offline sync endpoint
POST /api/v1/referrals/sync
Body: { "referrals": [ { ...referralData, "clientGeneratedId": "..." } ] }
Response 200: { "synced": [ { "clientGeneratedId", "referralId", "referralCode" } ] }
```

### 7.6 SMS Endpoints

```
POST /api/v1/referrals/:referralId/sms
Body: {
  "recipientMobile": "9XXXXXXXXX",  // The actual number — never stored raw
  "isAlternate": false
}
Response 200: { "smsLogId": "...", "status": "SENT" }
Response 200: { "status": "FAILED", "message": "Gateway error: ..." }

POST /api/v1/referrals/:referralId/sms/verbal
// Mark as verbally communicated when SMS is not possible
Response 200: { "smsLogId": "...", "status": "VERBAL" }
```

### 7.7 Ambulance Endpoint

```
POST /api/v1/referrals/:referralId/ambulance
Response 201: { "ambulanceRequestId": "...", "status": "REQUESTED" }
Response 503: { "error": { "code": "AMBULANCE_API_UNAVAILABLE",
                "helplineNumber": "108" } }

GET /api/v1/referrals/:referralId/ambulance
Response 200: { "status": "DISPATCHED", "requestedAt": "...", "dispatchedAt": "..." }
```

### 7.8 Teleconsultation Endpoints

```
POST /api/v1/teleconsult/sessions
Body: { "patientId": "..." }
Response 201: { "sessionId": "...", "sessionUrl": "https://esanjeevani.in/..." }

POST /api/v1/teleconsult/sessions/:sessionId/outcome
Body: { "outcome": "REFERRED" | "RESOLVED", "outcomeNotes": "..." }
Response 200: { "sessionId": "...", "outcome": "REFERRED" }
// Webhook alternative: eSanjeevani POSTs to /api/v1/webhooks/esanjeevani
```

### 7.9 Facility Data Management Endpoints

```
GET /api/v1/facilities/:facilityId
Response 200: { full facility detail with specialties and latest availability }

PATCH /api/v1/facilities/:facilityId/availability
// Facility Data Admin only
Body: { "totalBeds": 300, "occupiedBeds": 240 }
Response 200: { "availableBeds": 60, "updatedAt": "..." }

PATCH /api/v1/facilities/:facilityId/specialties/:specialtyId
// Facility Data Admin only
Body: { "isActive": false, "unavailableReason": "...", "expectedRestorationAt": "..." }
Response 200: { "facilityId", "specialtyId", "isActive": false }

POST /api/v1/admin/facilities
// State Admin only — add new facility
Body: { full facility object }
Response 201: { "facilityId": "..." }

POST /api/v1/admin/import/facilities
// Multipart file upload — Excel or CSV
Content-Type: multipart/form-data
Response 202: { "importLogId": "...", "message": "Processing import asynchronously" }

GET /api/v1/admin/import/:importLogId
Response 200: { "status": "COMPLETED", "importedRows": 15, "errorRows": 5,
               "errorSummary": [...] }
```

### 7.10 Analytics Endpoints

```
GET /api/v1/analytics/doctor
Query: fromDate?, toDate?
Response 200: { "totalReferrals", "byStatus", "byOutcome", "avgAcknowledgementMinutes",
               "referrals": [...] }

GET /api/v1/analytics/district
// DHO only
Query: fromDate?, toDate?, facilityTier?, urgency?
Response 200: { "totalReferrals", "byFacility", "bySpecialty", "byCondition",
               "urgencyDistribution", "acceptDeferRedirectRate",
               "avgAcknowledgementMinutes", "staleBedDataFacilities": [...] }

GET /api/v1/analytics/state
// State Admin only
Query: fromDate?, toDate?, district?
Response 200: { "totalReferrals", "byDistrict", "byTier", "interTierFlow",
               "top10Conditions", "outcomeDistribution",
               "avgAcknowledgementMinutes", "avgArrivalMinutes" }
```

### 7.11 Admin Endpoints

```
GET  /api/v1/admin/users
POST /api/v1/admin/users
PATCH /api/v1/admin/users/:userId
PATCH /api/v1/admin/users/:userId/deactivate

GET  /api/v1/admin/conditions
POST /api/v1/admin/conditions
PATCH /api/v1/admin/conditions/:conditionId
PATCH /api/v1/admin/conditions/:conditionId/deactivate

GET /api/v1/admin/audit-log
Query: userId?, action?, fromDate?, toDate?, entityType?
Response 200: { "logs": [...], "nextCursor": "..." }

GET /api/v1/health
Response 200: { "status": "ok", "db": "ok", "redis": "ok", "timestamp": "..." }
```

---

## 8. Authentication and Session Design

### 8.1 OTP Flow

```
Client                          Server                         Redis
  │                               │                              │
  │── POST /auth/request-otp ────▶│                              │
  │   { mobile: "9XXXXXXXXX" }    │                              │
  │                               │── hashMobile(mobile) ────────│
  │                               │── lookup User by mobileHash  │
  │                               │                              │
  │                               │── generateOTP() ────────────▶│
  │                               │   SET otp:{hash} {otp}       │
  │                               │   EX 300 (5 minutes)         │
  │                               │                              │
  │                               │── increment rate limit key ──▶│
  │                               │   INCR otp_limit:{hash}      │
  │                               │   (expires after 1 hour)     │
  │                               │                              │
  │                               │── sendSMS(mobile, otp) ──────│──▶ SMS Gateway
  │◀─ 200 { expiresInSeconds } ───│                              │
  │                               │                              │
  │── POST /auth/verify-otp ─────▶│                              │
  │   { mobile, otp: "123456" }   │                              │
  │                               │── GET otp:{hash} ────────────▶│
  │                               │◀─ "123456" ──────────────────│
  │                               │── compare OTPs               │
  │                               │── DEL otp:{hash} ────────────▶│
  │                               │── generateJWT(user)          │
  │◀─ 200 { token, user } ────────│                              │
```

### 8.2 JWT Design

```typescript
// JWT Payload
interface JwtPayload {
  sub: string;        // userId
  name: string;
  role: Role;
  facilityId: string | null;
  district: string | null;
  iat: number;
  exp: number;        // iat + 30 minutes (session timeout per BRD)
}

// JWT Secret: stored in secrets vault, never in code
// Algorithm: HS256 (HMAC-SHA256) for Phase 1;
//            RS256 (RSA) recommended for Phase 2 when multiple services join
```

### 8.3 Session Termination

- **Inactivity timeout:** JWT expiry is 30 minutes; client must detect a 401 response and redirect to login
- **Manual logout:** The token's `jti` (JWT ID) is added to a Redis blocklist with the same TTL as the remaining token lifetime; all subsequent requests with that token are rejected
- **Rate-limit key structure in Redis:**
  - `otp:{mobileHash}` → OTP value, TTL 300s
  - `otp_limit:{mobileHash}` → count of OTP requests, TTL 3600s
  - `jwt_blocklist:{jti}` → "1", TTL = remaining token lifetime

### 8.4 Mobile Number Handling

The raw mobile number is **never persisted** to the database or logs:

```typescript
function hashMobile(mobile: string): string {
  // Normalize: remove spaces, dashes, +91 prefix
  const normalized = mobile.replace(/\D/g, '').replace(/^91/, '');
  return crypto.createHash('sha256').update(normalized + MOBILE_HASH_SALT).digest('hex');
}
// MOBILE_HASH_SALT is a secrets-vault value; prevents rainbow table attacks
```

The last 4 digits (`mobileLastFour`) are stored for display only (e.g., "Sending OTP to XXXXXX7890").

---

## 9. Offline / PWA Architecture

### 9.1 Service Worker Strategy

The DHRS PWA uses a **cache-first** strategy for static assets and a **network-first + offline fallback** strategy for API calls during referral form submission.

```
┌─────────────────────────────────────────────────────────┐
│  Cached (Cache Storage — never stale for PWA shell)     │
│  - React bundle, CSS, fonts, images                     │
│  - i18n translation files                               │
│  - Condition list (refreshed on startup when online)    │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  Network-first (API calls)                              │
│  - Facility Finder search (requires network)            │
│  - My Referrals list (requires network)                 │
│  - Incoming Referrals dashboard                         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  Offline Queue (IndexedDB via idb library)              │
│  - POST /api/v1/referrals (form submissions)            │
│  - POST /api/v1/referrals/:id/sms (SMS triggers)        │
│  When network unavailable → save to IndexedDB queue     │
│  When network restores → Background Sync fires          │
│  → Service Worker flushes queue → POST to server        │
└─────────────────────────────────────────────────────────┘
```

### 9.2 Client-Side Referral ID Generation

When offline, the client cannot contact the server to generate a Referral Code. The flow:

```typescript
// Client generates a temporary UUID when offline
function generateClientReferralId(): string {
  return `OFFLINE-${crypto.randomUUID()}`;
}

// Stored in IndexedDB queue entry:
{
  clientGeneratedId: "OFFLINE-550e8400-e29b-41d4...",
  referralData: { ...formData },
  queuedAt: "2026-06-30T09:15:00Z",
  attempts: 0
}

// On sync, server accepts the clientGeneratedId and returns the real referral code:
// Response: { clientGeneratedId: "OFFLINE-550e...", referralCode: "TS-PHC-NLG-2026-00012346" }

// Client updates local state: replace offline ID with real code
// User is notified: "Your referral TS-PHC-NLG-2026-00012346 has been submitted."
```

### 9.3 Background Sync Registration

```javascript
// sw/backgroundSync.ts (Service Worker)
const QUEUE_NAME = 'dhrs-referral-queue';

self.addEventListener('sync', (event) => {
  if (event.tag === QUEUE_NAME) {
    event.waitUntil(flushOfflineQueue());
  }
});

async function flushOfflineQueue() {
  const db = await openDB('dhrs-offline', 1);
  const queue = await db.getAll('referralQueue');
  for (const entry of queue) {
    try {
      const response = await fetch('/api/v1/referrals/sync', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
                   'Authorization': `Bearer ${entry.token}` },
        body: JSON.stringify({ referrals: [entry.referralData] })
      });
      if (response.ok) {
        await db.delete('referralQueue', entry.id);
        // Notify the React app via BroadcastChannel
        new BroadcastChannel('dhrs-sync').postMessage({
          type: 'SYNC_COMPLETE',
          clientGeneratedId: entry.referralData.clientGeneratedId
        });
      }
    } catch (err) {
      // Will retry on next sync event
    }
  }
}
```

---

## 10. Facility Finder — Recommendation Engine Design

### 10.1 Algorithm

```
Input: conditionId, patientMandal, patientDistrict

Step 1: Resolve required specialty
  SELECT specialtyId FROM ConditionSpecialtyMap
  WHERE id = conditionId AND isActive = true
  ORDER BY priority ASC

Step 2: Get candidate facilities
  SELECT f.*, fa.availableBeds, fa.updatedAt AS bedUpdatedAt
  FROM Facility f
  JOIN FacilitySpecialty fs ON f.id = fs.facilityId
  LEFT JOIN LATERAL (
    SELECT availableBeds, updatedAt
    FROM FacilityAvailability
    WHERE facilityId = f.id
    ORDER BY updatedAt DESC
    LIMIT 1
  ) fa ON true
  WHERE
    fs.specialtyId = :specialtyId
    AND fs.isActive = true
    AND f.isActive = true
    AND f.tier > :referringFacilityTier  -- upward referral only
    AND f.district = :patientDistrict    -- home district first

Step 3: Calculate distance
  For each candidate facility:
    distance = haversine(patientMandalGps, facility.gpsLat, facility.gpsLng)
  (Mandal GPS centroid is pre-loaded from a mandal reference table)

Step 4: Rank
  Sort by:
    1. distanceKm ASC (primary)
    2. availableBeds DESC (secondary)

Step 5: Check bed staleness
  For each result:
    isBedDataStale = (NOW() - bedUpdatedAt) > 12 hours

Step 6: If no results in patient's district
  Repeat Step 2 with districts adjacent to patientDistrict
  (Adjacency defined in a static district_adjacency table)
  Set broadeningToNeighboringDistricts = true in response

Return top 10 results
```

### 10.2 Haversine Distance Calculation

```typescript
function haversineKm(lat1: number, lng1: number, lat2: number, lng2: number): number {
  const R = 6371; // Earth radius in km
  const dLat = toRad(lat2 - lat1);
  const dLng = toRad(lng2 - lng1);
  const a = Math.sin(dLat / 2) ** 2
    + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}
```

### 10.3 Mandal GPS Reference Table

A `MandalGPS` reference table stores the GPS centroid of each Telangana mandal (584 mandals):

```prisma
model MandalGps {
  id        String  @id @default(uuid())
  mandal    String  @db.VarChar(100)
  district  String  @db.VarChar(100)
  gpsLat    Decimal @db.Decimal(10, 7)
  gpsLng    Decimal @db.Decimal(10, 7)

  @@unique([mandal, district])
}
```

When a patient's mandal is entered, the system looks up the centroid and uses it as the distance origin.

---

## 11. SMS Integration Design

### 11.1 SMS Service Design

```typescript
// services/sms.service.ts

interface SmsPayload {
  recipientMobile: string;    // Raw mobile — used only to send, not stored
  templateId: string;         // DLT-registered template ID
  templateParams: Record<string, string>;
  referralId: string;
  triggeredByUserId: string;
  isAlternate: boolean;
}

async function sendReferralSms(payload: SmsPayload): Promise<SmsLog> {
  // 1. Compose the bilingual message using template params
  const messageText = composeBilingualMessage(payload.templateId, payload.templateParams);

  // 2. Call SMS gateway
  const result = await smsGateway.send({
    to: payload.recipientMobile,
    message: messageText,
    senderId: config.SMS_SENDER_ID,
    templateId: payload.templateId,
  });

  // 3. Log — store masked mobile only, never raw
  const maskedMobile = maskMobile(payload.recipientMobile);
  return prisma.smsLog.create({
    data: {
      referralId: payload.referralId,
      triggeredById: payload.triggeredByUserId,
      recipientMasked: maskedMobile,
      messageText,
      status: result.success ? 'SENT' : 'FAILED',
      gatewayMessageId: result.messageId,
      failureReason: result.error,
    }
  });
}

function maskMobile(mobile: string): string {
  // 9876543210 → XXXXXX3210
  const digits = mobile.replace(/\D/g, '');
  return 'X'.repeat(digits.length - 4) + digits.slice(-4);
}
```

### 11.2 Bilingual SMS Template

The patient SMS contains both Telugu and English. The template is DLT-registered:

```
Patient SMS Template (DLT-registered):
---
{రిఫరల్ ID}: {referralCode}
{ఆసుపత్రి}: {facilityNameTe}, {facilityAddressTe}
{విభాగం}: {departmentTe}
{అత్యవసరత}: {urgencyTe}
{ఫోన్}: {facilityPhone}

Referral ID: {referralCode}
Hospital: {facilityNameEn}, {facilityAddressEn}
Dept: {departmentEn}
Urgency: {urgencyEn}
Phone: {facilityPhone}
-TGDHRS
---
```

Facility names and department names in Telugu are stored as `nameTe` fields in the Facility and Specialty tables (added as optional columns if not already present).

### 11.3 SMS Retry via BullMQ

Failed SMS deliveries are retried using BullMQ:

```typescript
// workers/sms.worker.ts
const smsQueue = new Queue('sms-retry', { connection: redis });

// On SMS failure, enqueue a retry job
await smsQueue.add('retry', { smsLogId }, {
  delay: 60_000,       // Wait 1 minute before retry
  attempts: 3,
  backoff: { type: 'exponential', delay: 60_000 },
  removeOnComplete: true,
});
```

---

## 12. 108 Ambulance API Integration Design

### 12.1 Dispatch Flow

```typescript
// services/ambulance.service.ts

async function requestAmbulance(referralId: string, requestedByUserId: string) {
  const referral = await prisma.referral.findUnique({
    where: { id: referralId },
    include: { referringFacility: true, receivingFacility: true, patient: true }
  });

  const dispatchPayload = {
    pickupAddress: referral.referringFacility.address,
    pickupLat: referral.referringFacility.gpsLat,
    pickupLng: referral.referringFacility.gpsLng,
    destinationAddress: referral.receivingFacility.address,
    destinationLat: referral.receivingFacility.gpsLat,
    destinationLng: referral.receivingFacility.gpsLng,
    patientName: referral.patient.name,
    referralCode: referral.referralCode,
    urgency: referral.urgency,
    callerMobile: referral.referringFacility.contactNumber,
  };

  try {
    const response = await axios.post(config.AMBULANCE_API_URL, dispatchPayload, {
      headers: { 'Authorization': `Bearer ${config.AMBULANCE_API_KEY}` },
      timeout: 5000
    });

    return prisma.ambulanceRequest.create({
      data: {
        referralId,
        requestedById: requestedByUserId,
        status: 'REQUESTED',
        apiResponse: response.data,
      }
    });
  } catch (error) {
    // Log failure; return UNAVAILABLE signal to client
    throw new AmbulanceApiUnavailableError();
  }
}
```

### 12.2 Status Updates from GVK EMRI

GVK EMRI updates ambulance status via a webhook:

```
POST /api/v1/webhooks/ambulance
Body: { "referralCode": "TS-PHC-NLG-2026-00012345",
        "status": "DISPATCHED", "timestamp": "..." }
// Webhook validated by HMAC signature in X-GVK-Signature header
```

---

## 13. eSanjeevani Integration Design

### 13.1 Session Launch

eSanjeevani is launched via a deep link or API call that creates a session for the authenticated doctor:

```typescript
async function launchTeleconsult(doctorUserId: string, patientId?: string) {
  // Option A: Deep link (simpler, if eSanjeevani supports it)
  const sessionUrl = `${config.ESANJEEVANI_URL}/session?token=${await getEsanjeevaniToken(doctorUserId)}`;

  // Option B: API call to create session (preferred for session tracking)
  const response = await axios.post(config.ESANJEEVANI_API_URL + '/sessions', {
    doctorId: doctorUserId,
    dhrsReferenceId: crypto.randomUUID(),
  }, { headers: { Authorization: `Bearer ${config.ESANJEEVANI_API_KEY}` } });

  const session = await prisma.teleconsultSession.create({
    data: {
      initiatedById: doctorUserId,
      patientId,
      sessionUrl: response.data.sessionUrl,
    }
  });

  return { sessionId: session.id, sessionUrl: session.sessionUrl };
}
```

### 13.2 Outcome Handling

After the teleconsult ends, the outcome is captured either:
- **Via webhook** (eSanjeevani POSTs to `/api/v1/webhooks/esanjeevani`)
- **Via manual entry** (doctor selects outcome in DHRS UI before converting to referral)

If the outcome is `REFERRED`, the frontend transitions to the Referral Creation form with teleconsult notes pre-populated.

---

## 14. Notification and Escalation Engine Design

### 14.1 Receiving Facility Notification on Referral Creation

Triggered synchronously within the referral creation service:

```typescript
async function notifyReceivingFacility(referral: Referral) {
  // 1. In-app notification (real-time via polling or WebSocket if implemented)
  // Phase 1: Receiving facility sees it on next dashboard refresh (polling every 30s)

  // 2. SMS to facility emergency contact
  const facilityContact = referral.receivingFacility.emergencyContact
    ?? referral.receivingFacility.contactNumber;

  await smsService.sendFacilityAlert({
    recipientMobile: facilityContact,
    templateId: config.SMS_FACILITY_ALERT_TEMPLATE_ID,
    params: {
      referralCode: referral.referralCode,
      patientName: referral.patient.name,
      urgency: referral.urgency,
      condition: referral.provisionalDiagnosisCode,
      referringFacility: referral.referringFacility.name,
    }
  });

  // 3. Voice call for Emergency referrals
  if (referral.urgency === 'EMERGENCY') {
    await voiceCallService.call(facilityContact, referral.referralCode);
    // Voice call service uses SMS gateway's voice API or a separate IVR provider
  }
}
```

### 14.2 Escalation Timer Design (BullMQ)

```typescript
// services/escalation.service.ts

async function scheduleEscalation(referralId: string, urgency: ReferralUrgency) {
  const delayMs = urgency === 'EMERGENCY'
    ? 15 * 60 * 1000   // 15 minutes
    : 60 * 60 * 1000;  // 60 minutes for URGENT/ROUTINE

  await escalationQueue.add(
    'check-acknowledgement',
    { referralId, urgency },
    {
      delay: delayMs,
      jobId: `escalation-${referralId}`,  // Idempotent job ID
      removeOnComplete: true,
    }
  );
}

// workers/escalation.worker.ts
escalationWorker.process('check-acknowledgement', async (job) => {
  const { referralId, urgency } = job.data;

  const referral = await prisma.referral.findUnique({ where: { id: referralId } });

  // If already acknowledged, do nothing
  if (['ACCEPTED', 'DEFERRED', 'REDIRECTED', 'PATIENT_ARRIVED', 'OUTCOME_RECORDED']
       .includes(referral.status)) return;

  // Still unacknowledged — send DHO escalation
  const dho = await getDhoForDistrict(referral.receivingFacility.district);
  if (dho) {
    await smsService.sendDhoEscalation({
      recipientMobile: dho.mobile,  // Retrieved from User record for display only
      params: {
        referralCode: referral.referralCode,
        urgency,
        referringFacility: referral.referringFacility.name,
        receivingFacility: referral.receivingFacility.name,
        minutesElapsed: urgency === 'EMERGENCY' ? '15' : '60'
      }
    });
  }
});
```

### 14.3 Cancelling the Escalation Timer

When a referral is acknowledged before the timer fires, the job must be removed:

```typescript
async function cancelEscalation(referralId: string) {
  const job = await escalationQueue.getJob(`escalation-${referralId}`);
  if (job) await job.remove();
}

// Called in referral status update service when action = ACCEPT/DEFER/REDIRECT
```

---

## 15. PDF Generation Design

Referral PDFs are generated using Puppeteer (headless Chrome) rendering an HTML template with Telugu font support.

```typescript
// services/pdf.service.ts

async function generateReferralPdf(referralId: string): Promise<string> {
  const referral = await prisma.referral.findUnique({
    where: { id: referralId },
    include: { patient: true, referringFacility: true, receivingFacility: true, createdBy: true }
  });

  const html = renderReferralHtml(referral);  // Handlebars/Nunjucks template

  const browser = await puppeteer.launch({ args: ['--no-sandbox'] });
  const page = await browser.newPage();
  await page.setContent(html, { waitUntil: 'networkidle0' });
  const pdfBuffer = await page.pdf({
    format: 'A4',
    printBackground: true,
    margin: { top: '20mm', bottom: '20mm', left: '15mm', right: '15mm' }
  });
  await browser.close();

  // Upload to object storage
  const filePath = `referrals/${referralId}/summary.pdf`;
  await storage.upload(filePath, pdfBuffer, 'application/pdf');

  await prisma.referral.update({
    where: { id: referralId },
    data: { pdfPath: filePath }
  });

  return filePath;
}
```

PDF generation is enqueued as a BullMQ job after referral creation — it runs asynchronously and does not block the API response.

---

## 16. File Attachment Design

### 16.1 Upload Flow

```
Client                    Server (Express)              Object Storage
  │                            │                              │
  │── POST /referrals/:id/attachments ──▶│                   │
  │   multipart/form-data (file)         │                   │
  │                            │── validate size (≤ 10MB)    │
  │                            │── validate MIME type         │
  │                            │   (image/jpeg, image/png,   │
  │                            │    image/webp, application/pdf)
  │                            │                              │
  │                            │── generate storage path ─────│
  │                            │   referrals/{id}/{uuid}.ext  │
  │                            │                              │
  │                            │── stream upload ────────────▶│
  │                            │                              │
  │                            │── save ReferralAttachment    │
  │◀─ 201 { attachmentId } ────│                              │
```

### 16.2 Access Control for Attachments

Attachments are stored in private object storage. Download URLs are **pre-signed** with a short TTL (15 minutes):

```typescript
async function getAttachmentUrl(attachmentId: string, requestingUserId: string): Promise<string> {
  const attachment = await prisma.referralAttachment.findUnique({
    where: { id: attachmentId },
    include: { referral: true }
  });
  // Verify requesting user has access to this referral
  await assertReferralAccess(attachment.referral, requestingUserId);
  // Generate a pre-signed URL valid for 15 minutes
  return storage.getSignedUrl(attachment.filePath, 900);
}
```

---

## 17. Analytics and Reporting Design

### 17.1 Query Strategy

Analytics queries run against the **PostgreSQL read replica** to avoid impacting the primary database's transactional performance.

For the DHO and State dashboards, queries aggregate across potentially large datasets. Heavy queries are **pre-computed and cached in Redis** with a 30-minute TTL, refreshed on demand or on a scheduled job.

```typescript
// services/analytics.service.ts

async function getDistrictAnalytics(district: string, fromDate: Date, toDate: Date) {
  const cacheKey = `analytics:district:${district}:${fromDate.toISOString()}:${toDate.toISOString()}`;
  const cached = await redis.get(cacheKey);
  if (cached) return JSON.parse(cached);

  const result = await prismaReadReplica.$queryRaw`
    SELECT
      r.referring_facility_id,
      f.name AS facility_name,
      COUNT(*) AS total_referrals,
      COUNT(*) FILTER (WHERE r.status = 'ACCEPTED') AS accepted,
      COUNT(*) FILTER (WHERE r.status = 'DEFERRED') AS deferred,
      COUNT(*) FILTER (WHERE r.urgency = 'EMERGENCY') AS emergency,
      AVG(EXTRACT(EPOCH FROM (
        (SELECT changed_at FROM referral_status_log
         WHERE referral_id = r.id AND status = 'ACCEPTED'
         ORDER BY changed_at LIMIT 1) - r.created_at
      )) / 60) AS avg_ack_minutes
    FROM referrals r
    JOIN facilities f ON r.referring_facility_id = f.id
    WHERE f.district = ${district}
      AND r.created_at BETWEEN ${fromDate} AND ${toDate}
    GROUP BY r.referring_facility_id, f.name
    ORDER BY total_referrals DESC
  `;

  await redis.setEx(cacheKey, 1800, JSON.stringify(result));
  return result;
}
```

### 17.2 Excel Export

```typescript
import ExcelJS from 'exceljs';

async function exportToExcel(data: AnalyticsRow[]): Promise<Buffer> {
  const workbook = new ExcelJS.Workbook();
  const sheet = workbook.addWorksheet('Referral Analytics');
  sheet.columns = [
    { header: 'Facility', key: 'facilityName', width: 30 },
    { header: 'Total Referrals', key: 'totalReferrals', width: 15 },
    // ...
  ];
  sheet.addRows(data);
  return workbook.xlsx.writeBuffer() as Promise<Buffer>;
}
```

---

## 18. Security Design

### 18.1 Input Sanitisation

- All inputs validated via Zod schemas before processing
- Zod strips unknown fields by default (`.strict()` mode on all schemas)
- SQL injection: Prisma ORM uses parameterised queries exclusively — no raw string concatenation in queries
- XSS: React escapes all rendered values by default; never use `dangerouslySetInnerHTML`
- File upload: validate MIME type both from header and by reading file magic bytes (first 8 bytes); reject mismatches

### 18.2 HTTP Security Headers

Nginx configuration:

```nginx
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "
  default-src 'self';
  script-src 'self';
  style-src 'self' 'unsafe-inline';
  font-src 'self' data:;
  img-src 'self' data: blob:;
  connect-src 'self';
  frame-ancestors 'none';
" always;
```

### 18.3 Rate Limiting

```typescript
// Nginx: rate limit the login endpoint at the reverse proxy level
// limit_req_zone $binary_remote_addr zone=login:10m rate=10r/m;
// limit_req zone=login burst=5 nodelay;

// Express: additional rate limiting via express-rate-limit
const loginLimiter = rateLimit({
  windowMs: 60 * 60 * 1000,  // 1 hour
  max: 20,                    // 20 login attempts per IP per hour
  standardHeaders: true,
  legacyHeaders: false,
});
app.use('/api/v1/auth', loginLimiter);
```

### 18.4 Data Encryption

| Data | Encryption |
|------|------------|
| Database at rest | AES-256 at storage level (NIC MeghRaj managed) |
| All API traffic | TLS 1.3 (minimum TLS 1.2) |
| Mobile numbers | SHA-256 hash with salt (never stored raw) |
| Aadhaar | Last 4 digits only stored; full number never persisted |
| Attachments (object storage) | Server-side encryption (AES-256, NIC-managed key) |
| JWT | HMAC-SHA256 signed; stored in `httpOnly` cookie (not localStorage) to prevent XSS token theft |

### 18.5 JWT Storage — httpOnly Cookie

JWTs are stored in `httpOnly`, `Secure`, `SameSite=Strict` cookies — not in `localStorage` or `sessionStorage`:

```typescript
// On login response:
res.cookie('dhrs_token', token, {
  httpOnly: true,
  secure: true,          // HTTPS only
  sameSite: 'strict',
  maxAge: 30 * 60 * 1000 // 30 minutes
});
```

The React frontend does not read the JWT directly — the cookie is sent automatically with every API request.

---

## 19. Performance Design

### 19.1 Targets (from NFR)

| Operation | Target | How Achieved |
|-----------|--------|--------------|
| Page load | < 3 seconds on 4G | Code splitting; lazy loading; CDN for static assets |
| Facility Finder | < 3 seconds | Indexed DB queries; mandal GPS pre-loaded; results cached for 5 minutes in Redis per district+specialty pair |
| Referral submission | < 5 seconds | Synchronous DB write; PDF generation async; notification async via BullMQ |
| Dashboard load | < 5 seconds on 4G | Analytics pre-computed and cached; paginated results |

### 19.2 Database Query Optimizations

- **Connection pooling:** Prisma connection pool size configured for expected concurrent users (pilot: pool size 20)
- **Read replica routing:** All analytics and reporting queries routed to the read replica
- **N+1 prevention:** All Prisma queries use `include` to eager-load related models in one query
- **Pagination:** All list endpoints use cursor-based pagination; no offset pagination on large tables

### 19.3 Frontend Performance

- **Code splitting:** Each major page is a lazy-loaded React chunk
- **Condition list preload:** The condition/symptom dropdown is loaded on login and cached in Zustand — the Facility Finder search starts instantly
- **Debounce on search input:** Condition search is debounced 300ms to avoid firing on every keystroke
- **Optimistic UI:** Referral status updates show optimistically in the UI before the API confirms

---

## 20. Error Handling Strategy

### 20.1 API Error Codes

| HTTP Status | Error Code | Meaning |
|-------------|------------|---------|
| 400 | `VALIDATION_ERROR` | Request body failed Zod validation |
| 401 | `UNAUTHENTICATED` | No valid JWT |
| 401 | `INVALID_OTP` | OTP does not match |
| 401 | `OTP_EXPIRED` | OTP TTL elapsed |
| 403 | `UNAUTHORIZED` | Role does not permit this action |
| 404 | `NOT_FOUND` | Resource does not exist |
| 404 | `MOBILE_NOT_REGISTERED` | OTP requested for unregistered mobile |
| 409 | `DUPLICATE_REFERRAL` | Client submitted same offline referral twice |
| 429 | `OTP_RATE_LIMIT_EXCEEDED` | OTP request rate exceeded |
| 503 | `AMBULANCE_API_UNAVAILABLE` | 108 API unreachable |
| 503 | `SMS_GATEWAY_UNAVAILABLE` | SMS gateway unreachable |
| 500 | `INTERNAL_ERROR` | Unexpected server error |

In production, `INTERNAL_ERROR` responses never include stack traces or internal details in the response body — details are logged server-side only.

### 20.2 Graceful Degradation

| Failure | Degradation Behaviour |
|---------|----------------------|
| SMS gateway down | API returns 503 with `SMS_GATEWAY_UNAVAILABLE`; frontend prompts "Note as verbally communicated" |
| 108 API down | API returns 503 with `AMBULANCE_API_UNAVAILABLE` and helpline number; frontend shows helpline prominently |
| eSanjeevani down | Frontend catches error; "Teleconsult" button shows error message; user can proceed directly to Create Referral |
| DB read replica lag | Fall back to primary for reads (Prisma client configuration) |
| Redis unavailable | OTP flow fails gracefully with 503; BullMQ jobs accumulate and process when Redis recovers |
| Object storage down | Attachment upload fails with specific error; referral itself is not blocked |

---

## 21. Logging and Audit Design

### 21.1 Structured Application Logging (pino)

```typescript
// lib/logger.ts
import pino from 'pino';

export const logger = pino({
  level: process.env.LOG_LEVEL || 'info',
  redact: {
    paths: ['req.headers.authorization', '*.mobile', '*.aadhaar', '*.password'],
    censor: '[REDACTED]'
  },
  base: { service: 'dhrs-api', version: process.env.APP_VERSION }
});
```

Log format (JSON per line):
```json
{
  "level": "info",
  "time": "2026-06-30T08:30:00.000Z",
  "service": "dhrs-api",
  "version": "1.0.0",
  "action": "referral_created",
  "referralId": "550e8400-...",
  "userId": "a1b2c3...",
  "facilityId": "d4e5f6...",
  "urgency": "ROUTINE",
  "durationMs": 143
}
```

### 21.2 Audit Log Middleware

```typescript
// middleware/auditLog.ts
export function auditLog(action: string, getEntityId?: (req: Request) => string) {
  return async (req: Request, res: Response, next: NextFunction) => {
    res.on('finish', async () => {
      if (res.statusCode < 400) {  // Only log successful actions
        await prisma.auditLog.create({
          data: {
            userId: req.user?.id,
            action,
            entityType: getEntityId ? 'Referral' : undefined,
            entityId: getEntityId?.(req),
            ipAddress: req.ip,
            userAgent: req.headers['user-agent'],
            metadata: { method: req.method, path: req.path }
          }
        }).catch(err => logger.error({ err }, 'Failed to write audit log'));
      }
    });
    next();
  };
}

// Usage in routes:
router.post('/referrals',
  authenticate,
  authorize(['MEDICAL_OFFICER', 'ANM_ASHA']),
  validate(createReferralSchema),
  auditLog('referral_created', req => req.params.id),
  referralController.create
);
```

---

## 22. Internationalisation (i18n) Design

### 22.1 Translation File Structure

```json
// src/i18n/en/common.json
{
  "nav": {
    "findFacility": "Find a Facility",
    "createReferral": "Create Referral",
    "myReferrals": "My Referrals"
  },
  "urgency": {
    "ROUTINE": "Routine",
    "URGENT": "Urgent",
    "EMERGENCY": "Emergency"
  },
  "referral": {
    "chiefComplaint": "Chief Complaint",
    "selectFacility": "Select Receiving Facility"
  }
}

// src/i18n/te/common.json
{
  "nav": {
    "findFacility": "సౌకర్యం కనుగొనండి",
    "createReferral": "రెఫరల్ సృష్టించండి",
    "myReferrals": "నా రెఫరల్స్"
  },
  "urgency": {
    "ROUTINE": "సాధారణ",
    "URGENT": "అత్యవసర",
    "EMERGENCY": "అత్యంత అత్యవసర"
  }
}
```

### 22.2 Language Toggle

```typescript
// Language preference stored in localStorage
// Persists across sessions; defaults to Telugu if browser language = te

const { i18n } = useTranslation();
const toggleLanguage = () => {
  const next = i18n.language === 'en' ? 'te' : 'en';
  i18n.changeLanguage(next);
  localStorage.setItem('dhrs_lang', next);
  document.documentElement.setAttribute('lang', next);
};
```

### 22.3 Telugu Font Loading

```html
<!-- index.html -->
<link rel="preload" href="/fonts/NotoSansTelugu-Regular.woff2" as="font" crossorigin>
<link rel="preload" href="/fonts/NotoSans-Regular.woff2" as="font" crossorigin>
```

Fonts are self-hosted (not fetched from Google CDN at runtime) for offline PWA support.

---

## 23. FHIR R4 Compliance Layer

The FHIR R4 API layer is a thin translation layer over the internal data model. It is not the primary API — it is exposed for future ABDM integration.

### 23.1 FHIR Resources Exposed

| FHIR Resource | DHRS Entity | Endpoint |
|---------------|-------------|---------|
| `Patient` | Patient | `GET /fhir/R4/Patient/:id` |
| `ServiceRequest` | Referral | `GET /fhir/R4/ServiceRequest/:id` |
| `Organization` | Facility | `GET /fhir/R4/Organization/:id` |
| `Encounter` | Referral + Outcome | `GET /fhir/R4/Encounter/:id` |

### 23.2 FHIR Translation Example

```typescript
// services/fhir.service.ts
function referralToFhirServiceRequest(referral: Referral): fhir4.ServiceRequest {
  return {
    resourceType: 'ServiceRequest',
    id: referral.id,
    status: mapStatusToFhir(referral.status),
    intent: 'order',
    priority: mapUrgencyToFhir(referral.urgency),
    subject: { reference: `Patient/${referral.patientId}` },
    requester: { reference: `Organization/${referral.referringFacilityId}` },
    performer: [{ reference: `Organization/${referral.receivingFacilityId}` }],
    code: {
      coding: [{
        system: 'http://hl7.org/fhir/sid/icd-10',
        code: referral.provisionalDiagnosisCode,
      }]
    },
    reasonCode: [{ text: referral.chiefComplaint }],
    note: [{ text: referral.clinicalFindings }],
    authoredOn: referral.createdAt.toISOString(),
  };
}
```

---

## 24. Development Guidelines

### 24.1 Git Branching Strategy

```
main               → Production-ready code only; protected branch
│
├── develop        → Integration branch; all features merge here first
│   │
│   ├── feature/DHRS-123-facility-finder   → Feature branches
│   ├── feature/DHRS-124-referral-pdf
│   └── fix/DHRS-150-otp-rate-limit
│
└── release/1.0.0  → Release candidate branch; hotfixes merge here
```

- All PRs require at least 1 code review approval
- PRs to `main` require IT Lead approval in addition to developer review
- Commit messages follow Conventional Commits: `feat:`, `fix:`, `chore:`, `docs:`

### 24.2 Environment Variables

All secrets via environment variables injected at runtime. No `.env` files in the repository. See Appendix C for the full list.

### 24.3 Test Coverage Requirements

| Layer | Tool | Coverage Target |
|-------|------|----------------|
| Service layer (business logic) | Jest | ≥ 85% line coverage |
| API routes (integration) | Jest + Supertest | 100% of routes have at least one test |
| React components | Vitest + React Testing Library | ≥ 70% line coverage |
| Facility Finder algorithm | Jest | 100% (critical path) |
| Referral code generation | Jest | 100% (uniqueness, format) |

### 24.4 API Versioning

All API routes are versioned under `/api/v1/`. When breaking changes are needed in future phases, `/api/v2/` routes are added while `/api/v1/` continues to work.

### 24.5 Migrations

- Never edit a committed migration file — always create a new one
- Migration naming: `V{NNN}__{description}.sql` (Flyway convention) or Prisma auto-names
- Every PR that includes a schema change must include the migration file
- Migrations are applied automatically on deployment (Step P5 in Deployment Document)

---

## 25. Appendix A: Entity-Relationship Diagram

```
User ────────────────────────────── Facility
 │ role, mobileHash, facilityId      │ tier, district, gps
 │                                   │
 │                          ┌────────┤
 │                          │        │
 │                   FacilitySpecialty   FacilityAvailability
 │                          │        │   (beds, updatedBy)
 │                       Specialty   │
 │                          │        │
 │                   ConditionSpecialtyMap
 │
 ├── creates ──────────────────── Referral ──────── Patient
 │                                   │               (mobileHash)
 │                          ┌────────┼─────────┐
 │                          │        │         │
 │                  ReferralStatusLog│  ReferralAttachment
 │                                   │
 │                          ┌────────┼─────────┐
 │                          │        │         │
 │                  ReferralOutcome SmsLog  AmbulanceRequest
 │                                   │
 │                         TeleconsultSession
 │
 └── AuditLog (userId, action, entityId, ip)
```

---

## 26. Appendix B: Referral State Machine

```
                    ┌─────────┐
                    │ CREATED │ ◀─── POST /referrals (Medical Officer / ANM)
                    └────┬────┘
                         │  Receiving facility acts
              ┌──────────┼───────────┐
              ▼          ▼           ▼
       ┌──────────┐ ┌─────────┐ ┌──────────┐
       │ ACCEPTED │ │DEFERRED │ │REDIRECTED│
       └────┬─────┘ └─────────┘ └──────────┘
            │  Counter staff marks arrival
            ▼
     ┌──────────────┐
     │ PATIENT_     │
     │ ARRIVED      │
     └──────┬───────┘
            │  Specialist records outcome
            ▼
     ┌──────────────┐
     │ OUTCOME_     │
     │ RECORDED     │ (terminal state)
     └──────────────┘

Notes:
- DEFERRED and REDIRECTED are terminal from the receiving facility's perspective;
  the referring doctor may create a new referral to a different facility
- Escalation timer starts on CREATED for URGENT/EMERGENCY;
  cancelled when status transitions out of CREATED
```

---

## 27. Appendix C: Environment Variable Reference

```bash
# Application
NODE_ENV=production
PORT=3000
APP_VERSION=1.0.0
APP_BASE_URL=https://dhrs.telangana.gov.in

# Database
DATABASE_URL=postgresql://dhrs_app:<password>@db.dhrs.internal:5432/dhrs_prod
DATABASE_READ_REPLICA_URL=postgresql://dhrs_app:<password>@db-replica.dhrs.internal:5432/dhrs_prod
DATABASE_POOL_SIZE=20

# Redis
REDIS_URL=redis://redis.dhrs.internal:6379

# Auth
JWT_SECRET=<from-secrets-vault>
MOBILE_HASH_SALT=<from-secrets-vault>
OTP_VALIDITY_SECONDS=300
OTP_RATE_LIMIT_PER_HOUR=3
SESSION_TIMEOUT_MINUTES=30

# SMS
SMS_GATEWAY_URL=https://api.<provider>.in/sms
SMS_GATEWAY_API_KEY=<from-secrets-vault>
SMS_SENDER_ID=TGDHRS
SMS_OTP_TEMPLATE_ID=<DLT-template-id>
SMS_PATIENT_TEMPLATE_ID=<DLT-template-id>
SMS_FACILITY_ALERT_TEMPLATE_ID=<DLT-template-id>
SMS_DHO_ESCALATION_TEMPLATE_ID=<DLT-template-id>

# 108 Ambulance
AMBULANCE_API_URL=https://api.gvkemri.in/dispatch
AMBULANCE_API_KEY=<from-secrets-vault>
AMBULANCE_WEBHOOK_SECRET=<from-secrets-vault>

# eSanjeevani
ESANJEEVANI_API_URL=https://api.esanjeevani.in
ESANJEEVANI_API_KEY=<from-secrets-vault>
ESANJEEVANI_WEBHOOK_SECRET=<from-secrets-vault>

# Object Storage (S3-compatible)
STORAGE_ENDPOINT=https://storage.nic.in
STORAGE_ACCESS_KEY=<from-secrets-vault>
STORAGE_SECRET_KEY=<from-secrets-vault>
STORAGE_BUCKET=dhrs-prod-attachments
STORAGE_REGION=ap-south-1

# Business Rules
BED_STALENESS_THRESHOLD_HOURS=12
MAX_ATTACHMENT_SIZE_MB=10
EMERGENCY_ESCALATION_MINUTES=15
URGENT_ESCALATION_MINUTES=60
FACILITY_FINDER_RESULTS_LIMIT=10

# Logging
LOG_LEVEL=info
```

---

*End of Document*

---

*Version 1.0 — June 30, 2026*
*Prepared for Department of Health, Medical and Family Welfare, Government of Telangana / NIC Telangana*
*Technical review required from: Development Lead, NIC Engineer, Security Officer*
*This document must be updated whenever a significant architectural decision changes during implementation.*
