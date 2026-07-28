# Solution Design Document (SDD)
## Digital Hospital Referral System (DHRS)
### Including Technical Architecture

---

**Document Version:** 1.0
**Date:** June 29, 2026
**Status:** Draft for Review
**Standard:** IEEE 1016 aligned
**Parent Documents:**
- BRD v1.2 — Digital Hospital Referral System
- FRD v1.0 — Digital Hospital Referral System
- SRS v1.0 — Digital Hospital Referral System

**Prepared For:** Department of Health, Medical and Family Welfare, Telangana
**Prepared By:** Solution Architecture Team

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-06-29 | Draft | Initial SDD derived from SRS v1.0 |

---

## Table of Contents

1. [Introduction and Purpose](#1-introduction-and-purpose)
2. [Solution Overview](#2-solution-overview)
3. [Technical Architecture](#3-technical-architecture)
4. [Technology Stack](#4-technology-stack)
5. [Application Layer Design](#5-application-layer-design)
6. [Frontend Design](#6-frontend-design)
7. [Backend API Design](#7-backend-api-design)
8. [Database Design](#8-database-design)
9. [Facility Finder Engine — Detailed Design](#9-facility-finder-engine--detailed-design)
10. [Offline and PWA Design](#10-offline-and-pwa-design)
11. [Notification and Background Job Design](#11-notification-and-background-job-design)
12. [Integration Design](#12-integration-design)
13. [Security Design](#13-security-design)
14. [Deployment Architecture](#14-deployment-architecture)
15. [DevOps and CI/CD Pipeline](#15-devops-and-cicd-pipeline)
16. [Monitoring, Logging, and Observability](#16-monitoring-logging-and-observability)
17. [Disaster Recovery and Backup](#17-disaster-recovery-and-backup)
18. [Design Decisions and Trade-offs](#18-design-decisions-and-trade-offs)
19. [Appendices](#19-appendices)

---

## 1. Introduction and Purpose

### 1.1 Purpose

This Solution Design Document (SDD) translates the requirements defined in the System Requirements Specification (SRS v1.0) into a concrete technical design. It describes:

- The overall technical architecture of the DHRS
- The technology choices made and the reasons for them
- The design of each major system component
- The database schema
- Integration patterns with external systems
- Security controls at the implementation level
- Deployment topology on NIC MeghRaj cloud
- DevOps, monitoring, and disaster recovery approach

This document is the primary reference for the development team during implementation.

### 1.2 Scope

This document covers the complete Phase 1 technical design. Phase 2 items (Aadhaar eKYC authentication, ABHA integration, Employee ID login) are noted where they affect design decisions but are not fully designed here.

### 1.3 Design Goals

| Goal | Detail |
|------|--------|
| **Simplicity** | Minimal moving parts; avoid over-engineering for a government-deployed system with limited DevOps maturity |
| **Offline resilience** | Core referral workflow must function on 2G/3G; referral form usable offline |
| **Accessibility** | Works on low-end Android phones; Telugu + English; GIGW-compliant |
| **Security** | Patient data protected at rest and in transit; no PII in logs or URLs |
| **Maintainability** | Small team can operate; configuration-driven behaviour; structured logs |
| **Cost efficiency** | NIC MeghRaj hosting; open-source stack where approved |

---

## 2. Solution Overview

### 2.1 What Is Being Built

The DHRS is a **server-rendered + API-driven web application** with a **Progressive Web App (PWA) shell** for offline capability. It is a single product with multiple role-based views, not a microservices mesh.

```
┌──────────────────────────────────────────────────────────────────────┐
│                        DHRS — System at a Glance                    │
│                                                                      │
│  Web Browser (Staff)                                                 │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │  PWA Shell (cached)          Live Pages (server-rendered)      │  │
│  │  - Referral form             - Facility Finder results         │  │
│  │  - Patient reg form          - Dashboards                      │  │
│  │  - Offline queue (IndexedDB) - Incoming referrals              │  │
│  └──────────────────────────────┬─────────────────────────────────┘  │
└─────────────────────────────────┼────────────────────────────────────┘
                                  │ HTTPS / REST API
                    ┌─────────────▼──────────────┐
                    │     Application Server      │
                    │  - REST API (JSON)          │
                    │  - Auth / Session           │
                    │  - Business Logic           │
                    │  - Facility Finder Engine   │
                    │  - PDF Generator            │
                    │  - Background Job Queue     │
                    └──────┬──────────┬───────────┘
                           │          │
              ┌────────────▼──┐  ┌────▼──────────────┐
              │  PostgreSQL   │  │  Object Store      │
              │  (primary DB) │  │  (PDFs,            │
              │               │  │   attachments,     │
              └───────────────┘  │   import files)    │
                                 └────────────────────┘
                    │ Outbound integrations
        ┌───────────┼───────────────┐
        ▼           ▼               ▼
  SMS Gateway   108 Ambulance   eSanjeevani
  (TRAI DLT)    (GVK EMRI)      (Deep Link)
```

### 2.2 Key Design Decisions (Summary)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Architecture style | Monolith (modular) | Simpler ops; sufficient for scale; avoid microservices complexity |
| Backend language | Python (Django) | NIC-approved; large talent pool; excellent geospatial, PDF, and ORM libraries |
| Frontend approach | Server-side rendered + REST + PWA | Works on low-end devices; offline via PWA; no heavy SPA framework |
| Database | PostgreSQL | Open-source; PostGIS for geospatial queries; strong JSONB support; NIC MeghRaj supported |
| Geospatial | PostGIS extension | Native SQL distance queries replace application-layer Haversine calculations |
| Job queue | Celery + Redis | Async notifications, escalation timers, offline sync processing |
| PDF generation | WeasyPrint (server-side) | Server-generated PDFs with Telugu Unicode font support |
| Object store | NIC MeghRaj Object Storage (S3-compatible) | Required for government hosting |
| Containerisation | Docker + Docker Compose (NIC-compatible) | Portability; reproducible environments |
| SMS vendor | NIC-empanelled gateway (MSG91 or BSNL) | DLT compliance; government empanelment |

---

## 3. Technical Architecture

### 3.1 Logical Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          PRESENTATION TIER                                  │
│                                                                             │
│  ┌─────────────────────────────┐   ┌─────────────────────────────────────┐  │
│  │   PWA Offline Shell         │   │   Server-Rendered HTML Pages        │  │
│  │   (Service Worker)          │   │   (Django Templates + HTMX)         │  │
│  │   - Caches: form pages,     │   │   - Facility Finder results          │  │
│  │     static assets           │   │   - Dashboards (Chart.js)           │  │
│  │   - IndexedDB: offline      │   │   - Referral tracking               │  │
│  │     referral queue          │   │   - Admin panels                    │  │
│  └─────────────────────────────┘   └─────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────┘
                              │ HTTPS (TLS 1.2+)
┌─────────────────────────────▼────────────────────────────────────────────────┐
│                           APPLICATION TIER                                   │
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐   │
│  │   Nginx          │  │   Gunicorn       │  │   Celery Workers         │   │
│  │   (Reverse proxy │  │   (WSGI app      │  │   (Background tasks:     │   │
│  │    + TLS         │  │    server,       │  │    notifications,        │   │
│  │    termination   │  │    N workers)    │  │    escalation timers,    │   │
│  │    + static      │  │                  │  │    PDF gen,              │   │
│  │    file serving) │  │   Django App     │  │    SMS dispatch,         │   │
│  │                  │  │   - REST API     │  │    expiry checks)        │   │
│  │                  │  │   - Auth         │  └──────────────────────────┘   │
│  │                  │  │   - RBAC         │                                 │
│  │                  │  │   - Facility     │  ┌──────────────────────────┐   │
│  │                  │  │     Finder       │  │   Celery Beat            │   │
│  │                  │  │   - Referral     │  │   (Periodic scheduler:   │   │
│  │                  │  │     engine       │  │    08:00 digest,         │   │
│  │                  │  │   - Notif.       │  │    expiry sweep,         │   │
│  │                  │  │     events       │  │    health checks)        │   │
│  └──────────────────┘  └──────────────────┘  └──────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────▼────────────────────────────────────────────────┐
│                              DATA TIER                                       │
│                                                                              │
│  ┌──────────────────────────┐  ┌──────────────┐  ┌────────────────────────┐ │
│  │   PostgreSQL 15          │  │  Redis 7     │  │  NIC Object Storage    │ │
│  │   + PostGIS 3            │  │  (Celery     │  │  (S3-compatible)       │ │
│  │                          │  │   broker +   │  │                        │ │
│  │   Primary: all entities  │  │   result     │  │  Buckets:              │ │
│  │   Read Replica: Finder   │  │   backend +  │  │  - referral-pdfs/      │ │
│  │   queries + analytics    │  │   session    │  │  - attachments/        │ │
│  │                          │  │   cache +    │  │  - imports/            │ │
│  │   AES-256 at rest        │  │   OTP store) │  │  - error-reports/      │ │
│  └──────────────────────────┘  └──────────────┘  └────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────────┘
                              │ Outbound HTTPS
        ┌─────────────────────┼───────────────────┐
        ▼                     ▼                   ▼
  ┌──────────────┐   ┌──────────────────┐  ┌──────────────────┐
  │  SMS Gateway │   │  108 Ambulance   │  │  eSanjeevani     │
  │  REST API    │   │  REST API        │  │  Deep Link URL   │
  │  (DLT-reg'd) │   │  + Webhook       │  │  (NHA)           │
  └──────────────┘   └──────────────────┘  └──────────────────┘
```

### 3.2 Physical Deployment Topology (NIC MeghRaj)

```
NIC MeghRaj Data Centre
┌────────────────────────────────────────────────────────────────────────┐
│                         Virtual Private Cloud (VPC)                    │
│                                                                        │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │                    DMZ / Public Subnet                          │  │
│  │   ┌───────────────────────────────────────────────────────┐    │  │
│  │   │   Load Balancer (NIC-provided or HAProxy)              │    │  │
│  │   │   - TLS termination (wildcard cert from NIC CA)        │    │  │
│  │   │   - Health check routing                               │    │  │
│  │   │   - Rate limiting at network edge                      │    │  │
│  │   └──────────────────────┬────────────────────────────────┘    │  │
│  └─────────────────────────-│───────────────────────────────────── ┘  │
│                             │                                          │
│  ┌──────────────────────────▼──────────────────────────────────────┐  │
│  │                    Application Subnet                            │  │
│  │                                                                  │  │
│  │   ┌─────────────┐    ┌─────────────┐    ┌──────────────────┐   │  │
│  │   │  App VM 1   │    │  App VM 2   │    │  Worker VM       │   │  │
│  │   │  Nginx      │    │  Nginx      │    │  Celery Workers  │   │  │
│  │   │  Gunicorn   │    │  Gunicorn   │    │  Celery Beat     │   │  │
│  │   │  Django     │    │  Django     │    │  (3–5 workers)   │   │  │
│  │   └─────────────┘    └─────────────┘    └──────────────────┘   │  │
│  │                                                                  │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                      Data Subnet                                 │  │
│  │                                                                  │  │
│  │  ┌──────────────────────┐    ┌────────────────┐                 │  │
│  │  │  PostgreSQL Primary  │    │  Redis         │                 │  │
│  │  │  (Managed / VM)      │────│  (VM or        │                 │  │
│  │  │                      │    │   Managed)     │                 │  │
│  │  │  PostgreSQL Replica  │    └────────────────┘                 │  │
│  │  │  (Read Replica)      │                                       │  │
│  │  └──────────────────────┘                                       │  │
│  │                                                                  │  │
│  │  ┌──────────────────────────────────────────────────────────┐   │  │
│  │  │  NIC Object Storage (S3-compatible API)                  │   │  │
│  │  │  Buckets: referral-pdfs / attachments / imports          │   │  │
│  │  └──────────────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                        │
└────────────────────────────────────────────────────────────────────────┘
         │ Outbound HTTPS (egress only, through NAT gateway)
         ▼
   External APIs: SMS Gateway, 108 API, eSanjeevani
```

### 3.3 Network Security Groups

| Group | Inbound Allowed | Outbound Allowed |
|-------|-----------------|-----------------|
| Load Balancer | Port 443 from 0.0.0.0/0 (internet) | Port 8000 to App Subnet |
| App Subnet | Port 8000 from Load Balancer only | Port 5432 to Data Subnet; Port 6379 to Data Subnet; Port 443 to internet (SMS/108/eSanjeevani) |
| Data Subnet | Port 5432 from App Subnet; Port 6379 from App Subnet | None outbound |
| Worker VM | Same as App Subnet | Same as App Subnet |

---

## 4. Technology Stack

### 4.1 Approved Technology Choices

| Layer | Technology | Version | Justification |
|-------|-----------|---------|---------------|
| **Backend language** | Python | 3.11+ | NIC-approved; mature ecosystem; Django has strong built-in security |
| **Web framework** | Django | 4.2 LTS | LTS support until April 2026+; batteries-included (ORM, auth, admin, forms, CSRF) |
| **API layer** | Django REST Framework (DRF) | 3.14+ | Mature REST API toolkit for Django |
| **WSGI server** | Gunicorn | 21.x | Production WSGI server; plays well with Nginx |
| **Reverse proxy** | Nginx | 1.24+ | TLS termination; static file serving; rate limiting |
| **Database** | PostgreSQL | 15+ | Open-source; ACID; PostGIS support; NIC MeghRaj supported |
| **Geospatial extension** | PostGIS | 3.3+ | Native distance calculations replace application-level Haversine |
| **Cache / Message broker** | Redis | 7.x | Celery broker; session cache; OTP storage; rate-limit counters |
| **Task queue** | Celery | 5.3+ | Async notifications; escalation timers; PDF generation |
| **Periodic tasks** | Celery Beat | 5.3+ | Scheduled jobs (daily digest, expiry sweeps) |
| **PDF generation** | WeasyPrint | 60.x | Server-side PDF from HTML+CSS; supports Telugu Unicode fonts (Noto Sans Telugu) |
| **QR code** | qrcode (Python) | 7.x | Generates QR code PNG embedded in referral PDF |
| **Frontend templating** | Django Templates | Built-in | Server-side rendered HTML; no heavy SPA |
| **Frontend interactivity** | HTMX | 1.9+ | Ajax-style partial page updates without a JS framework; ideal for low-literacy users on slow connections |
| **Charts** | Chart.js | 4.x | Lightweight; no heavy dependency; client-side chart rendering |
| **PWA / Offline** | Workbox | 7.x | Service worker library; cache strategies; Background Sync API |
| **Offline storage** | IndexedDB (via idb library) | — | Browser-side storage for offline referral queue |
| **File scanning** | ClamAV | 1.1+ | Open-source virus scanner for uploaded attachments |
| **Object storage client** | boto3 | 1.28+ | S3-compatible API client for NIC Object Storage |
| **Field encryption** | django-encrypted-fields | — | Application-layer AES-256 for Aadhaar field |
| **Environment config** | python-decouple | — | Reads config from .env / environment variables |
| **ORM migrations** | Django Migrations | Built-in | Schema version control |
| **Testing** | pytest + pytest-django | — | Unit and integration tests |
| **Code quality** | flake8, black, isort | — | Linting and formatting |
| **Containerisation** | Docker + Docker Compose | 24.x | Reproducible environments; NIC-compatible |

### 4.2 Language Considerations

- **Telugu font in PDFs:** Noto Sans Telugu (Google Fonts, OFL licensed) bundled with the application. WeasyPrint renders it correctly in server-generated PDFs.
- **Telugu in web UI:** Unicode UTF-8 throughout; Django's template system is Unicode-native. Browser renders Telugu natively on modern Android and desktop.
- **Telugu SMS:** Gateway must support Unicode (UCS-2) encoding for Telugu characters.

---

## 5. Application Layer Design

### 5.1 Django Application Structure

```
dhrs/                          ← Django project root
├── manage.py
├── dhrs/                      ← Project settings package
│   ├── settings/
│   │   ├── base.py            ← Shared settings
│   │   ├── production.py      ← Production overrides
│   │   └── test.py            ← Test overrides
│   ├── urls.py                ← Root URL dispatcher
│   ├── celery.py              ← Celery app config
│   └── wsgi.py
│
├── apps/
│   ├── auth_users/            ← Authentication, OTP, User management
│   │   ├── models.py          ← User, OTPRecord
│   │   ├── views.py           ← Login, OTP verify, logout
│   │   ├── api/               ← DRF serializers, viewsets
│   │   ├── services.py        ← OTP generation, rate limiting, session
│   │   └── tasks.py           ← Welcome SMS dispatch
│   │
│   ├── facilities/            ← Facility registry, capacity, specialty
│   │   ├── models.py          ← Facility, FacilityAvailability, FacilitySpecialty, Specialty
│   │   ├── views.py           ← Registry CRUD, bed update, import
│   │   ├── api/               ← DRF serializers, viewsets
│   │   ├── services.py        ← Import validation, import commit
│   │   ├── finder.py          ← Facility Finder engine (core algorithm)
│   │   └── tasks.py           ← Stale data alert, import processing
│   │
│   ├── patients/              ← Patient registration and lookup
│   │   ├── models.py          ← Patient
│   │   ├── views.py
│   │   ├── api/
│   │   └── services.py        ← Duplicate detection, Aadhaar encryption
│   │
│   ├── referrals/             ← Referral lifecycle
│   │   ├── models.py          ← Referral, ReferralStatusLog, Attachment
│   │   ├── views.py           ← Create, detail, cancel, list
│   │   ├── api/
│   │   ├── services.py        ← Status state machine, ID generation, PDF
│   │   ├── pdf.py             ← WeasyPrint PDF generation
│   │   └── tasks.py           ← Expiry sweep, PDF generation task
│   │
│   ├── sms/                   ← Patient SMS and system SMS
│   │   ├── models.py          ← SMSLog
│   │   ├── services.py        ← SMS gateway client, template rendering
│   │   └── tasks.py           ← Async SMS dispatch, retry logic
│   │
│   ├── notifications/         ← In-app notification centre
│   │   ├── models.py          ← Notification
│   │   ├── views.py           ← Notification list, mark read
│   │   └── events.py          ← Event dispatcher (triggered by referral state changes)
│   │
│   ├── ambulance/             ← 108 integration
│   │   ├── models.py          ← AmbulanceRequest
│   │   ├── services.py        ← GVK EMRI API client
│   │   ├── views.py           ← Request dispatch, webhook receiver
│   │   └── tasks.py           ← Async dispatch
│   │
│   ├── teleconsult/           ← eSanjeevani integration
│   │   ├── models.py          ← TeleconsultEncounter
│   │   └── views.py           ← Initiate, record outcome
│   │
│   ├── analytics/             ← Dashboards and reports
│   │   ├── views.py           ← MO, DHO, State dashboards
│   │   ├── queries.py         ← Aggregation queries (use read replica)
│   │   └── exporters.py       ← PDF and Excel export
│   │
│   └── administration/        ← Admin panel, audit log, config
│       ├── models.py          ← AuditLog, SystemConfig, ImportLog
│       ├── views.py           ← Admin panel screens
│       └── middleware.py      ← Audit logging middleware
│
├── templates/                 ← Django HTML templates
│   ├── base.html              ← Base layout (nav, footer, lang toggle)
│   ├── auth_users/
│   ├── facilities/
│   ├── referrals/
│   ├── analytics/
│   └── pdf/                   ← PDF-specific templates (WeasyPrint)
│
├── static/                    ← Static assets
│   ├── css/
│   ├── js/
│   │   ├── htmx.min.js
│   │   ├── chart.min.js
│   │   ├── workbox-sw.js
│   │   └── offline.js         ← IndexedDB queue management
│   ├── fonts/                 ← Noto Sans Telugu, Noto Sans
│   └── sw.js                  ← Service worker (Workbox)
│
├── locale/                    ← Translation files
│   ├── en/LC_MESSAGES/
│   │   └── django.po
│   └── te/LC_MESSAGES/        ← Telugu translations
│       └── django.po
│
└── requirements/
    ├── base.txt
    ├── production.txt
    └── test.txt
```

### 5.2 Django Settings Architecture

```python
# dhrs/settings/base.py (key settings)

INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'rest_framework',
    'django_celery_beat',
    'apps.auth_users',
    'apps.facilities',
    'apps.patients',
    'apps.referrals',
    'apps.sms',
    'apps.notifications',
    'apps.ambulance',
    'apps.teleconsult',
    'apps.analytics',
    'apps.administration',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',    # i18n
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'apps.administration.middleware.AuditLogMiddleware',
    'apps.administration.middleware.RoleAccessMiddleware',
]

# Session via Redis (HTTP-only cookie)
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'session'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = True       # HTTPS only
SESSION_COOKIE_SAMESITE = 'Strict'
SESSION_COOKIE_AGE = 1800          # 30 minutes inactivity — reset on each request

# Security headers
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC = ("'self'",)       # No inline scripts

# Database routing: analytics queries → read replica
DATABASE_ROUTERS = ['dhrs.routers.AnalyticsRouter']

# Internationalisation
LANGUAGE_CODE = 'en'
LANGUAGES = [('en', 'English'), ('te', 'Telugu')]
LOCALE_PATHS = [BASE_DIR / 'locale']
USE_I18N = True

# Celery
CELERY_BROKER_URL = config('REDIS_URL')
CELERY_RESULT_BACKEND = config('REDIS_URL')
CELERY_TASK_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']

# File uploads
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024   # 10 MB
ALLOWED_UPLOAD_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.pdf']
```

### 5.3 Database Router

```python
# dhrs/routers.py
class AnalyticsRouter:
    """Route analytics and Facility Finder queries to the read replica."""
    analytics_apps = {'analytics', 'facilities'}

    def db_for_read(self, model, **hints):
        if model._meta.app_label in self.analytics_apps:
            if hints.get('replica', False):
                return 'replica'
        return 'default'

    def db_for_write(self, model, **hints):
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return db == 'default'
```

---

## 6. Frontend Design

### 6.1 Approach: Server-Side Rendering + HTMX

The DHRS uses **Django Templates** for server-side rendering with **HTMX** for interactive partial updates. This approach is chosen because:

- Pages load fast on 2G/3G (server sends pre-rendered HTML, not JSON that a JS framework must process)
- No complex JavaScript framework (React, Vue, Angular) reduces the maintenance burden and works better on low-end Android devices
- HTMX provides "reactive" behaviour (dynamic search, inline updates) without a full SPA
- Offline capability is added via a **service worker (Workbox)** that caches form pages

### 6.2 Page Layout

```
┌──────────────────────────────────────────────────────────────┐
│  [Govt of Telangana Logo]   DHRS   [🌐 EN/TE]  [🔔 3]  [👤] │
│  [Offline Banner if offline]                                  │
├──────────────────────────────────────────────────────────────┤
│  [Role-specific sidebar nav]   │   [Main content area]        │
│                                │                              │
│  MO / ASHA:                    │   (Screen content rendered   │
│  ▶ Find Facility               │    here by Django template)  │
│  ▶ My Referrals                │                              │
│  ▶ New Patient                 │                              │
│                                │                              │
│  SPEC / COUNTER:               │                              │
│  ▶ Incoming Referrals          │                              │
│  ▶ Mark Patient Arrived        │                              │
│                                │                              │
│  FDA / SUPT:                   │                              │
│  ▶ Update Facility Status      │                              │
│  ▶ Import Data                 │                              │
└──────────────────────────────────────────────────────────────┘
```

### 6.3 HTMX Usage Pattern

HTMX is used for:

| Interaction | HTMX Behaviour |
|-------------|---------------|
| Facility Finder search | `hx-post` on form submit → server returns facility cards HTML → `hx-target` swaps the results div |
| Patient name search (debounce) | `hx-get` with `hx-trigger="keyup changed delay:400ms"` → returns patient match list |
| Incoming referrals auto-refresh | `hx-get` with `hx-trigger="every 120s"` → refreshes referral list div silently |
| Bed count update | `hx-post` inline → server calculates available beds → returns updated row |
| Mark specialty unavailable | `hx-post` → returns updated specialty row inline |
| Notification badge | `hx-get` with `hx-trigger="every 60s"` → updates notification count badge |

```html
<!-- Example: Facility Finder form with HTMX -->
<form hx-post="/finder/search/"
      hx-target="#finder-results"
      hx-indicator="#search-spinner"
      hx-swap="innerHTML">
  {% csrf_token %}
  <select name="mandal" required>...</select>
  <select name="condition" required>...</select>
  <input type="text" name="icd10" placeholder="ICD-10 code (optional)">
  <fieldset>
    <legend>Urgency</legend>
    <label><input type="radio" name="urgency" value="Routine"> Routine</label>
    <label><input type="radio" name="urgency" value="Urgent"> Urgent</label>
    <label><input type="radio" name="urgency" value="Emergency"> Emergency</label>
  </fieldset>
  <button type="submit">Find Facility</button>
  <span id="search-spinner" class="htmx-indicator">Searching...</span>
</form>
<div id="finder-results"></div>
```

### 6.4 Internationalisation (i18n)

Django's i18n framework handles Telugu/English switching.

```python
# Template usage
{% load i18n %}
<button>{% trans "Send SMS to Patient" %}</button>

# locale/te/LC_MESSAGES/django.po
msgid "Send SMS to Patient"
msgstr "రోగికి SMS పంపండి"
```

The language toggle sets `LANGUAGE_SESSION_KEY` in the session:

```python
# views/language_toggle
def set_language(request):
    lang = request.POST.get('language', 'en')  # 'en' or 'te'
    translation.activate(lang)
    request.session[translation.LANGUAGE_SESSION_KEY] = lang
    return redirect(request.META.get('HTTP_REFERER', '/'))
```

### 6.5 Responsive Design

- **CSS framework:** Custom CSS with CSS Grid and Flexbox — no external framework dependency
- **Breakpoints:** Mobile-first; 360px base; 768px tablet; 1024px desktop
- **Touch targets:** All buttons and links min 44×44px enforced via CSS `.btn { min-height: 44px; min-width: 44px; }`
- **Font:** Noto Sans (Latin) + Noto Sans Telugu loaded from `/static/fonts/` (not external CDN)

---

## 7. Backend API Design

### 7.1 API Architecture

The system uses a hybrid approach:
- **Server-rendered pages** for most screens (Facility Finder, referral forms, dashboards)
- **REST API endpoints** for:
  - PWA offline sync (referral submission from offline queue)
  - HTMX partial requests
  - Ambulance webhook callback (from 108 API)
  - Health check endpoint

### 7.2 Core API Endpoints

#### Authentication

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/api/v1/auth/otp/request/` | No | Request OTP for a mobile number |
| POST | `/api/v1/auth/otp/verify/` | No | Verify OTP; creates session |
| POST | `/api/v1/auth/logout/` | Yes | Invalidate session |

#### Facility Finder

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/finder/search/` | Yes (ASHA, MO) | HTMX endpoint; returns facility cards HTML |
| GET | `/api/v1/facilities/` | Yes (SADMIN) | List all facilities (admin) |
| POST | `/api/v1/facilities/` | Yes (SADMIN) | Create facility |
| GET | `/api/v1/facilities/{id}/` | Yes | Facility detail |
| PUT | `/api/v1/facilities/{id}/` | Yes (SADMIN) | Update facility |
| POST | `/api/v1/facilities/{id}/availability/` | Yes (FDA, SUPT) | Update bed availability |
| POST | `/api/v1/facilities/import/` | Yes (FDA, SADMIN) | Bulk import |

#### Patient

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| GET | `/api/v1/patients/search/` | Yes | Search by mobile or name |
| POST | `/api/v1/patients/` | Yes (ASHA, MO, COUNTER) | Create patient |
| GET | `/api/v1/patients/{id}/` | Yes | Patient detail |
| PUT | `/api/v1/patients/{id}/` | Yes (MO, SADMIN) | Edit patient |

#### Referral

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/api/v1/referrals/` | Yes (ASHA, MO) | Create referral |
| GET | `/api/v1/referrals/{id}/` | Yes | Referral detail |
| POST | `/api/v1/referrals/{id}/cancel/` | Yes (referring staff) | Cancel referral |
| POST | `/api/v1/referrals/{id}/accept/` | Yes (SPEC, SUPT) | Accept referral |
| POST | `/api/v1/referrals/{id}/defer/` | Yes (SPEC, SUPT) | Defer referral |
| POST | `/api/v1/referrals/{id}/redirect/` | Yes (SPEC, SUPT) | Redirect referral |
| POST | `/api/v1/referrals/{id}/mark-arrived/` | Yes (COUNTER, SPEC, SUPT) | Mark patient arrived |
| POST | `/api/v1/referrals/{id}/outcome/` | Yes (SPEC) | Record outcome |
| POST | `/api/v1/referrals/{id}/sms/` | Yes (ASHA, MO) | Trigger patient SMS |
| GET | `/api/v1/referrals/{id}/pdf/` | Yes | Download referral PDF |

#### Offline Sync

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/api/v1/sync/referrals/` | Yes | Submit offline-queued referrals (batch) |

#### Ambulance

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/api/v1/referrals/{id}/ambulance/` | Yes (ASHA, MO) | Request 108 ambulance |
| POST | `/api/v1/webhooks/ambulance/` | Shared secret header | Ambulance status callback from 108 |

#### Health

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| GET | `/health/` | No | System health check |

### 7.3 API Response Format

All API endpoints return JSON in a consistent envelope:

```json
// Success
{
  "status": "success",
  "data": { ... },
  "meta": {
    "request_id": "uuid",
    "timestamp": "2026-06-29T10:34:00+05:30"
  }
}

// Error
{
  "status": "error",
  "error": {
    "code": "INVALID_OTP",
    "message": "OTP is incorrect. 2 attempts remaining.",
    "field": "otp"   // optional: field-level error
  },
  "meta": {
    "request_id": "uuid",
    "timestamp": "2026-06-29T10:34:00+05:30"
  }
}
```

### 7.4 DRF Serializer Example — Referral Create

```python
# apps/referrals/api/serializers.py

class ReferralCreateSerializer(serializers.Serializer):
    patient_id = serializers.UUIDField()
    receiving_facility_id = serializers.UUIDField()
    required_specialty_id = serializers.UUIDField()
    urgency = serializers.ChoiceField(choices=['Routine', 'Urgent', 'Emergency'])
    chief_complaint = serializers.CharField(max_length=500)
    duration_of_complaint = serializers.CharField(max_length=100)
    examination_findings = serializers.CharField(max_length=1000, required=False)
    provisional_diagnosis_code = serializers.CharField(max_length=10, required=False)
    provisional_diagnosis_text = serializers.CharField(max_length=500)
    reason_for_referral = serializers.ChoiceField(choices=REASON_CHOICES)
    reason_other_text = serializers.CharField(required=False)
    override_reason = serializers.CharField(required=False)
    # offline_temp_id: client-generated UUID for offline sync reconciliation
    offline_temp_id = serializers.CharField(required=False, max_length=50)

    def validate(self, data):
        # If override_reason not provided but facility is not in top-3 finder results,
        # validation will be enforced in the service layer (requires finder context)
        if data.get('reason_for_referral') == 'Other' and not data.get('reason_other_text'):
            raise serializers.ValidationError(
                {'reason_other_text': 'Required when reason is Other.'})
        return data
```

### 7.5 Middleware

```python
# apps/administration/middleware.py

class AuditLogMiddleware:
    """Logs every mutating API call to the AuditLog table."""
    MUTATING_METHODS = {'POST', 'PUT', 'PATCH', 'DELETE'}

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.method in self.MUTATING_METHODS and hasattr(request, 'user') \
                and request.user.is_authenticated:
            AuditLog.objects.create(
                user_id=request.user.pk,
                user_role=request.user.role,
                facility_id=request.user.facility_id,
                action_type=self._derive_action(request),
                ip_address_masked=self._mask_ip(request.META.get('REMOTE_ADDR', '')),
            )
        return response

    def _mask_ip(self, ip):
        parts = ip.split('.')
        if len(parts) == 4:
            parts[3] = 'xxx'
            return '.'.join(parts)
        return ip

    def _derive_action(self, request):
        # Map URL pattern to action enum
        path = request.path
        if '/referrals/' in path and request.method == 'POST':
            return 'CREATE_REFERRAL'
        # ... etc
        return 'API_CALL'


class RoleAccessMiddleware:
    """Attaches role-checking helpers to the request."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if hasattr(request, 'user') and request.user.is_authenticated:
            request.dhrs_role = request.user.role
            request.dhrs_facility_id = request.user.facility_id
            request.dhrs_district = request.user.district
        return self.get_response(request)
```

---

## 8. Database Design

### 8.1 Entity Relationship Diagram

```
┌──────────────┐       ┌────────────────────┐      ┌───────────────────┐
│    Patient   │──────<│      Referral       │>─────│    Facility       │
│              │  1:N  │                    │  N:1  │  (referring &     │
│  patient_id  │       │  referral_id (PK)  │       │   receiving)      │
│  full_name   │       │  patient_id (FK)   │       │                   │
│  dob         │       │  referring_fac_id  │       │  facility_id      │
│  sex         │       │  receiving_fac_id  │       │  name             │
│  village     │       │  referring_user_id │       │  short_code       │
│  mandal      │       │  urgency           │       │  tier             │
│  district    │       │  current_status    │       │  district         │
│  mobile_hash │       │  chief_complaint   │       │  mandal           │
│  aadhaar_enc │       │  ...               │       │  address          │
└──────────────┘       └────────────────────┘       │  gps_lat          │
                              │    │                 │  gps_lon          │
                         1:N  │    │ 1:N             │  total_beds       │
                              │    │                 │  is_active        │
              ┌───────────────┘    └──────┐          └───────────────────┘
              ▼                           ▼                    │
  ┌─────────────────────┐  ┌──────────────────────┐           │ 1:N
  │  ReferralStatusLog  │  │    ReferralOutcome    │  ┌────────▼───────────────┐
  │                     │  │                      │  │  FacilityAvailability  │
  │  log_id             │  │  referral_id (FK)    │  │                        │
  │  referral_id (FK)   │  │  confirmed_diag      │  │  record_id             │
  │  status             │  │  treatment_summary   │  │  facility_id (FK)      │
  │  changed_by         │  │  outcome_type        │  │  occupied_beds         │
  │  changed_at         │  │  discharge_date      │  │  available_beds        │
  └─────────────────────┘  └──────────────────────┘  │  updated_by            │
                                                      │  updated_at            │
                                                      └────────────────────────┘
                                                               │
                                                               │ (separate from)
                                                      ┌────────▼───────────────┐
                                                      │  FacilitySpecialty     │
                                                      │                        │
                                                      │  facility_id (FK)      │
                                                      │  specialty_id (FK)     │
                                                      │  is_active             │
                                                      │  unavail_reason        │
                                                      │  restoration_date      │
                                                      └────────────────────────┘
                                                               │
                                                      ┌────────▼───────────────┐
                                                      │     Specialty          │
                                                      │                        │
                                                      │  specialty_id          │
                                                      │  specialty_name        │
                                                      │  is_active             │
                                                      └────────────────────────┘
                                                               │
                                                      ┌────────▼───────────────┐
                                                      │ ConditionSpecialtyMap  │
                                                      │                        │
                                                      │  map_id                │
                                                      │  condition_label       │
                                                      │  icd10_range           │
                                                      │  specialty_id (FK)     │
                                                      │  priority_order        │
                                                      │  is_active             │
                                                      └────────────────────────┘
```

### 8.2 Key Table DDL

```sql
-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Facility table with PostGIS geometry column
CREATE TABLE facility (
    facility_id     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    facility_name   VARCHAR(200) NOT NULL,
    short_code      VARCHAR(20) NOT NULL UNIQUE,
    tier            VARCHAR(5) NOT NULL CHECK (tier IN ('SC','PHC','CHC','AH','DH','TH')),
    district        VARCHAR(100) NOT NULL,
    mandal          VARCHAR(100) NOT NULL,
    address         TEXT NOT NULL,
    gps_location    GEOMETRY(Point, 4326) NOT NULL,  -- PostGIS point (lon, lat, SRID=4326)
    contact_number  VARCHAR(15) NOT NULL,
    emergency_contact VARCHAR(15),
    total_beds      INTEGER NOT NULL CHECK (total_beds > 0),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_by      UUID NOT NULL REFERENCES dhrs_user(user_id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Spatial index for distance queries
CREATE INDEX idx_facility_gps ON facility USING GIST (gps_location);
-- Index for tier-based filtering
CREATE INDEX idx_facility_tier ON facility (tier, is_active);
-- Index for district-based filtering
CREATE INDEX idx_facility_district ON facility (district, is_active);

-- Patient table
CREATE TABLE patient (
    patient_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name           VARCHAR(100) NOT NULL,
    date_of_birth       DATE NOT NULL,
    sex                 VARCHAR(10) NOT NULL CHECK (sex IN ('Male','Female','Other')),
    village             VARCHAR(100) NOT NULL,
    mandal              VARCHAR(100) NOT NULL,
    district            VARCHAR(100) NOT NULL,
    mobile_primary_hash CHAR(64) NOT NULL UNIQUE,   -- SHA-256 of mobile number
    mobile_alt_hash     CHAR(64),
    mobile_primary_masked VARCHAR(15) NOT NULL,      -- "98XXXXX456"
    aadhaar_encrypted   BYTEA,                       -- AES-256 encrypted
    abha_id             CHAR(14),
    created_by          UUID NOT NULL REFERENCES dhrs_user(user_id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_by          UUID REFERENCES dhrs_user(user_id),
    updated_at          TIMESTAMPTZ
);

CREATE INDEX idx_patient_mobile ON patient (mobile_primary_hash);
CREATE INDEX idx_patient_name ON patient USING GIN (to_tsvector('simple', full_name));

-- Referral table
CREATE TABLE referral (
    referral_id                 VARCHAR(30) PRIMARY KEY,
    patient_id                  UUID NOT NULL REFERENCES patient(patient_id),
    referring_facility_id       UUID NOT NULL REFERENCES facility(facility_id),
    referring_user_id           UUID NOT NULL REFERENCES dhrs_user(user_id),
    receiving_facility_id       UUID NOT NULL REFERENCES facility(facility_id),
    required_specialty_id       UUID NOT NULL REFERENCES specialty(specialty_id),
    urgency                     VARCHAR(10) NOT NULL CHECK (urgency IN ('Routine','Urgent','Emergency')),
    chief_complaint             TEXT NOT NULL,
    duration_of_complaint       VARCHAR(100) NOT NULL,
    examination_findings        TEXT,
    provisional_diagnosis_code  VARCHAR(10),
    provisional_diagnosis_text  VARCHAR(500) NOT NULL,
    reason_for_referral         VARCHAR(50) NOT NULL,
    reason_other_text           TEXT,
    override_reason             TEXT,
    current_status              VARCHAR(20) NOT NULL DEFAULT 'CREATED',
    teleconsult_notes           TEXT,
    offline_temp_id             VARCHAR(50),
    created_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_referral_receiving_fac ON referral (receiving_facility_id, current_status);
CREATE INDEX idx_referral_referring_fac ON referral (referring_facility_id, created_at DESC);
CREATE INDEX idx_referral_status ON referral (current_status);
CREATE INDEX idx_referral_urgency ON referral (urgency, current_status);
CREATE INDEX idx_referral_patient ON referral (patient_id);

-- Referral status log
CREATE TABLE referral_status_log (
    log_id              BIGSERIAL PRIMARY KEY,
    referral_id         VARCHAR(30) NOT NULL REFERENCES referral(referral_id),
    status              VARCHAR(20) NOT NULL,
    changed_by_user_id  UUID REFERENCES dhrs_user(user_id),
    changed_by_system   BOOLEAN NOT NULL DEFAULT FALSE,
    changed_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    notes               TEXT
);

CREATE INDEX idx_rsl_referral ON referral_status_log (referral_id, changed_at DESC);

-- Facility availability
CREATE TABLE facility_availability (
    record_id       BIGSERIAL PRIMARY KEY,
    facility_id     UUID NOT NULL REFERENCES facility(facility_id),
    occupied_beds   INTEGER NOT NULL CHECK (occupied_beds >= 0),
    available_beds  INTEGER GENERATED ALWAYS AS (
                        (SELECT total_beds FROM facility f WHERE f.facility_id = facility_id)
                        - occupied_beds
                    ) STORED,
    updated_by      UUID NOT NULL REFERENCES dhrs_user(user_id),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Latest availability per facility (used by Finder)
CREATE INDEX idx_fa_facility_time ON facility_availability (facility_id, updated_at DESC);

-- User table
CREATE TABLE dhrs_user (
    user_id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name       VARCHAR(100) NOT NULL,
    mobile_hash     CHAR(64) NOT NULL UNIQUE,  -- SHA-256 of mobile
    mobile_masked   VARCHAR(15) NOT NULL,
    role            VARCHAR(10) NOT NULL CHECK (role IN ('ASHA','MO','SPEC','COUNTER','FDA','SUPT','DHO','SADMIN')),
    facility_id     UUID REFERENCES facility(facility_id),
    district        VARCHAR(100),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_by      UUID,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_login_at   TIMESTAMPTZ
);

CREATE INDEX idx_user_mobile ON dhrs_user (mobile_hash);
CREATE INDEX idx_user_facility ON dhrs_user (facility_id, is_active);
CREATE INDEX idx_user_district ON dhrs_user (district, role);

-- Sequence table for Referral IDs (per facility per year)
CREATE TABLE referral_sequence (
    facility_short_code VARCHAR(20) NOT NULL,
    year                INTEGER NOT NULL,
    last_sequence       BIGINT NOT NULL DEFAULT 0,
    PRIMARY KEY (facility_short_code, year)
);
```

### 8.3 Referral ID Generation (Concurrency-Safe)

```python
# apps/referrals/services.py

from django.db import transaction

def generate_referral_id(facility_short_code: str, year: int) -> str:
    """
    Atomically increment the sequence and return a formatted Referral ID.
    Uses SELECT FOR UPDATE to prevent race conditions under concurrent submissions.
    """
    with transaction.atomic():
        seq_obj, created = ReferralSequence.objects.select_for_update().get_or_create(
            facility_short_code=facility_short_code,
            year=year,
            defaults={'last_sequence': 0}
        )
        seq_obj.last_sequence += 1
        seq_obj.save(update_fields=['last_sequence'])
        sequence = seq_obj.last_sequence

    return f"TS-{facility_short_code}-{year}-{sequence:08d}"
```

### 8.4 Database Performance Optimisations

| Optimisation | Detail |
|-------------|--------|
| PostGIS spatial index | `GIST` index on `facility.gps_location` makes distance queries O(log n) rather than full-table scan |
| GIN full-text index | Patient name search uses PostgreSQL full-text search (`to_tsvector`) for fast partial matching |
| Covering index on referral | `(receiving_facility_id, current_status)` composite index serves the Incoming Referrals dashboard without a table scan |
| Read replica routing | Analytics and Facility Finder queries (read-heavy, latency-tolerant) routed to read replica |
| Latest availability subquery | Materialized view (refreshed every 5 minutes) of latest `facility_availability` per facility, to avoid repeated `MAX(updated_at)` subqueries in Finder |
| Connection pooling | PgBouncer (transaction mode) sits between Django and PostgreSQL; prevents connection exhaustion under concurrent users |

---

## 9. Facility Finder Engine — Detailed Design

### 9.1 Algorithm

The Facility Finder is the most performance-critical component. It uses PostGIS for distance calculation.

```python
# apps/facilities/finder.py

from django.db import models
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D
from django.contrib.gis.geos import Point
from django.utils import timezone
from datetime import timedelta

STALE_THRESHOLD_HOURS = 12  # From SystemConfig

class FacilityFinderEngine:

    def __init__(self, referring_facility, patient_mandal_coords, condition_label,
                 icd10_code, urgency):
        self.referring_facility = referring_facility
        self.patient_point = Point(
            patient_mandal_coords['longitude'],
            patient_mandal_coords['latitude'],
            srid=4326
        )
        self.condition_label = condition_label
        self.icd10_code = icd10_code
        self.urgency = urgency

    def find(self):
        # Step 1: Map condition to required specialties
        specialty_ids = self._map_condition_to_specialties()
        if not specialty_ids:
            return [], 'NO_SPECIALTY_MAPPING'

        # Step 2: Filter + rank within district
        results = self._query_facilities(specialty_ids, district=self.referring_facility.district)

        # Step 3: Expand to neighbouring districts if < 3 results
        if len(results) < 3:
            neighbour_results = self._query_facilities(
                specialty_ids,
                neighbouring_districts=self._get_neighbouring_districts(),
                exclude_district=self.referring_facility.district
            )
            results = results + [
                {**r, 'outside_district': True} for r in neighbour_results
            ]

        return results[:5], 'OK'  # Cap at 5 results

    def _map_condition_to_specialties(self):
        filters = models.Q(is_active=True)
        if self.condition_label:
            filters &= models.Q(condition_label__icontains=self.condition_label)
        if self.icd10_code:
            filters |= models.Q(icd10_range__icontains=self.icd10_code)

        return list(
            ConditionSpecialtyMap.objects
            .filter(filters)
            .order_by('priority_order')
            .values_list('specialty_id', flat=True)
            .distinct()
        )

    def _query_facilities(self, specialty_ids, district=None,
                          neighbouring_districts=None, exclude_district=None):
        stale_cutoff = timezone.now() - timedelta(hours=STALE_THRESHOLD_HOURS)

        # Get the latest availability record per facility (via materialized view)
        latest_avail = LatestFacilityAvailability.objects.filter(
            facility__is_active=True
        )

        qs = Facility.objects.filter(
            is_active=True,
            facilityspecialty__specialty_id__in=specialty_ids,
            facilityspecialty__is_active=True,
        ).distinct()

        # Tier filter: >= referring facility tier
        tier_order = {'SC': 1, 'PHC': 2, 'CHC': 3, 'AH': 4, 'DH': 5, 'TH': 6}
        referring_tier_level = tier_order[self.referring_facility.tier]
        eligible_tiers = [t for t, v in tier_order.items() if v >= referring_tier_level]
        qs = qs.filter(tier__in=eligible_tiers)

        # District filter
        if district:
            qs = qs.filter(district=district)
        if neighbouring_districts:
            qs = qs.filter(district__in=neighbouring_districts)
        if exclude_district:
            qs = qs.exclude(district=exclude_district)

        # Annotate with distance from patient's mandal
        qs = qs.annotate(
            distance_km=Distance('gps_location', self.patient_point) / 1000
        )

        # Join latest availability
        qs = qs.prefetch_related(
            models.Prefetch(
                'facilityavailability_set',
                queryset=FacilityAvailability.objects.order_by('-updated_at')[:1],
                to_attr='latest_avail'
            )
        )

        # Filter by bed availability (Emergency: include all; others: exclude zero-bed)
        results = []
        for facility in qs.order_by('distance_km')[:20]:  # Pre-fetch top 20 by distance
            avail = facility.latest_avail[0] if facility.latest_avail else None
            available_beds = avail.available_beds if avail else None
            last_updated = avail.updated_at if avail else None
            is_stale = (last_updated is None or last_updated < stale_cutoff)

            # Skip zero-bed facilities for non-emergency (unless stale data)
            if self.urgency != 'Emergency':
                if available_beds is not None and available_beds == 0 and not is_stale:
                    continue

            results.append({
                'facility': facility,
                'distance_km': round(float(facility.distance_km), 1),
                'available_beds': available_beds,
                'last_updated': last_updated,
                'is_stale': is_stale,
                'is_at_capacity': (available_beds == 0),
                'outside_district': False,
            })

        # Sort: distance asc, then available_beds desc (null beds treated as 0)
        results.sort(key=lambda r: (
            r['distance_km'],
            -(r['available_beds'] or 0)
        ))

        return results
```

### 9.2 Mandal Centroid Lookup

Each mandal has a representative GPS coordinate (centroid) stored in a `MandatCentroid` reference table. This is used as the patient's location for distance calculations.

```sql
CREATE TABLE mandal_centroid (
    mandal      VARCHAR(100) NOT NULL,
    district    VARCHAR(100) NOT NULL,
    centroid    GEOMETRY(Point, 4326) NOT NULL,
    PRIMARY KEY (mandal, district)
);
CREATE INDEX idx_mandal_centroid ON mandal_centroid USING GIST (centroid);
```

---

## 10. Offline and PWA Design

### 10.1 Service Worker Strategy (Workbox)

```javascript
// static/sw.js — Service worker using Workbox

importScripts('/static/js/workbox-sw.js');

// Precache static assets and form pages
workbox.precaching.precacheAndRoute([
  { url: '/static/css/main.css', revision: '__HASH__' },
  { url: '/static/js/htmx.min.js', revision: '__HASH__' },
  { url: '/static/fonts/NotoSansTelugu-Regular.woff2', revision: '__HASH__' },
  { url: '/referrals/new/', revision: null },      // Referral form page
  { url: '/patients/new/', revision: null },       // Patient registration page
  { url: '/offline/', revision: null },            // Generic offline fallback
]);

// Cache-first for static assets
workbox.routing.registerRoute(
  /\/static\/.*/,
  new workbox.strategies.CacheFirst({
    cacheName: 'static-assets',
    plugins: [new workbox.expiration.ExpirationPlugin({ maxEntries: 60 })]
  })
);

// Network-first for API calls (fall back gracefully)
workbox.routing.registerRoute(
  /\/api\/v1\/.*/,
  new workbox.strategies.NetworkFirst({
    cacheName: 'api-cache',
    plugins: [new workbox.expiration.ExpirationPlugin({ maxEntries: 20 })]
  })
);

// Background Sync for offline referral submissions
const bgSyncPlugin = new workbox.backgroundSync.BackgroundSyncPlugin(
  'referral-sync-queue',
  { maxRetentionTime: 24 * 60 }  // Retry for up to 24 hours
);

workbox.routing.registerRoute(
  /\/api\/v1\/sync\/referrals\//,
  new workbox.strategies.NetworkOnly({ plugins: [bgSyncPlugin] }),
  'POST'
);
```

### 10.2 Offline Referral Queue (IndexedDB)

```javascript
// static/js/offline.js

import { openDB } from '/static/js/idb.js';

const DB_NAME = 'dhrs-offline';
const STORE_NAME = 'pending-referrals';

async function getDB() {
  return openDB(DB_NAME, 1, {
    upgrade(db) {
      db.createObjectStore(STORE_NAME, { keyPath: 'tempId' });
    }
  });
}

// Save referral to IndexedDB when offline
export async function saveReferralOffline(formData) {
  const tempId = `TEMP-${crypto.randomUUID()}`;
  const db = await getDB();
  await db.put(STORE_NAME, {
    tempId,
    data: Object.fromEntries(formData),
    savedAt: new Date().toISOString()
  });
  return tempId;
}

// Get all pending referrals
export async function getPendingReferrals() {
  const db = await getDB();
  return db.getAll(STORE_NAME);
}

// Remove after successful sync
export async function removePendingReferral(tempId) {
  const db = await getDB();
  await db.delete(STORE_NAME, tempId);
}

// Auto-sync on network restore
window.addEventListener('online', async () => {
  const pending = await getPendingReferrals();
  if (pending.length === 0) return;

  showSyncBanner(`Submitting ${pending.length} offline referral(s)...`);

  for (const item of pending) {
    try {
      const resp = await fetch('/api/v1/sync/referrals/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
        body: JSON.stringify({ offline_temp_id: item.tempId, ...item.data })
      });
      if (resp.ok) {
        const result = await resp.json();
        await removePendingReferral(item.tempId);
        showSyncSuccess(item.tempId, result.data.referral_id);
      }
    } catch (err) {
      console.error('Sync failed for', item.tempId, err);
    }
  }
});

// Detect offline status and show banner
window.addEventListener('offline', () => showOfflineBanner());
window.addEventListener('online', () => hideOfflineBanner());
```

### 10.3 Offline Referral Form Handling

The referral form (server-rendered Django template) includes a JavaScript intercept:

```javascript
// In referral create page template
document.getElementById('referral-form').addEventListener('submit', async (e) => {
  if (!navigator.onLine) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const tempId = await saveReferralOffline(formData);
    showMessage(`Referral saved offline (ID: ${tempId}). Will be submitted when connected.`);
  }
  // If online: let form submit normally to Django
});
```

---

## 11. Notification and Background Job Design

### 11.1 Celery Task Architecture

```
Event occurs in Django view/API
        │
        ▼
events.py — dispatch_referral_event(event_type, referral_id)
        │
        ▼
Celery Task Queue (Redis broker)
        │
        ├── send_facility_notification.delay(referral_id)
        │     ├── Dashboard notification record created (DB)
        │     └── SMS to facility contact via SMS gateway
        │
        ├── send_emergency_voice_call.delay(referral_id)  [Emergency only]
        │
        └── schedule_escalation_check.apply_async(
              args=[referral_id],
              countdown=900  # 15 min for Emergency, 3600 for Routine/Urgent
            )
```

### 11.2 Key Celery Tasks

```python
# apps/notifications/tasks.py

from celery import shared_task
from django.utils import timezone

@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_sms_task(self, recipient_number_hash, message_body, sms_type,
                   referral_id=None, template_id=None):
    """Async SMS dispatch with retry."""
    try:
        gateway = SMSGatewayClient()
        status = gateway.send(
            to=decrypt_mobile(recipient_number_hash),
            body=message_body,
            template_id=template_id
        )
        SMSLog.objects.create(
            referral_id=referral_id,
            sms_type=sms_type,
            recipient_masked=mask_mobile(decrypt_mobile(recipient_number_hash)),
            message_body=message_body,
            status='Sent' if status.accepted else 'Failed',
            dispatched_at=timezone.now()
        )
    except Exception as exc:
        raise self.retry(exc=exc)


@shared_task
def check_referral_escalation(referral_id, escalation_type):
    """
    Called after a delay. If referral is still CREATED/ACKNOWLEDGED, escalate to DHO.
    escalation_type: 'emergency_15min' or 'routine_1hr'
    """
    referral = Referral.objects.get(pk=referral_id)
    if referral.current_status in ('CREATED', 'ACKNOWLEDGED'):
        dho = DHOUser.objects.filter(district=referral.referring_facility.district).first()
        if dho:
            send_sms_task.delay(
                recipient_number_hash=dho.mobile_hash,
                message_body=f"DHRS Alert: Referral {referral_id} ({referral.urgency}) "
                             f"unacknowledged at {referral.receiving_facility.facility_name}. "
                             f"Please follow up.",
                sms_type='DHO_ESCALATION',
                referral_id=referral_id
            )
        Notification.objects.create(
            user=dho,
            referral_id=referral_id,
            message=f"Referral {referral_id} escalated — unacknowledged",
            notification_type='ESCALATION'
        )


@shared_task
def daily_stale_data_digest():
    """Run at 08:00 IST daily. Send DHOs list of facilities with stale bed data."""
    stale_cutoff = timezone.now() - timedelta(hours=24)
    for district in District.objects.all():
        stale_facilities = Facility.objects.filter(
            district=district.name,
            is_active=True
        ).exclude(
            facilityavailability__updated_at__gte=stale_cutoff
        )
        if stale_facilities.exists():
            dho = DHOUser.objects.filter(district=district.name).first()
            if dho:
                names = ', '.join(f.facility_name for f in stale_facilities[:5])
                send_sms_task.delay(
                    recipient_number_hash=dho.mobile_hash,
                    message_body=f"DHRS: {stale_facilities.count()} facility(ies) in "
                                 f"{district.name} have not updated bed data in 24+ hrs: {names}",
                    sms_type='STALE_DATA_DIGEST'
                )


@shared_task
def expire_routine_referrals():
    """Daily sweep: auto-expire Routine referrals older than 7 days in ACCEPTED status."""
    expiry_date = timezone.now() - timedelta(days=7)
    expired = Referral.objects.filter(
        urgency='Routine',
        current_status='ACCEPTED',
        created_at__lt=expiry_date
    )
    for referral in expired:
        ReferralService.transition_status(
            referral, new_status='EXPIRED', changed_by_system=True,
            notes='Auto-expired: no patient arrival within 7 days'
        )
        Notification.objects.create(
            user_id=referral.referring_user_id,
            referral_id=referral.referral_id,
            message=f"Referral {referral.referral_id} has expired (no patient arrival in 7 days)",
            notification_type='REFERRAL_EXPIRED'
        )
```

### 11.3 Celery Beat Schedule

```python
# dhrs/celery.py

from celery.schedules import crontab

app.conf.beat_schedule = {
    'daily-stale-data-digest': {
        'task': 'apps.notifications.tasks.daily_stale_data_digest',
        'schedule': crontab(hour=8, minute=0),  # 08:00 IST daily
    },
    'expire-routine-referrals': {
        'task': 'apps.referrals.tasks.expire_routine_referrals',
        'schedule': crontab(hour=1, minute=0),  # 01:00 IST daily (low traffic)
    },
    'refresh-availability-matview': {
        'task': 'apps.facilities.tasks.refresh_latest_availability_view',
        'schedule': 300.0,  # Every 5 minutes
    },
}
```

---

## 12. Integration Design

### 12.1 SMS Gateway Integration

```python
# apps/sms/services.py

import requests
from django.conf import settings
import logging

logger = logging.getLogger('dhrs.sms')

class SMSGatewayClient:
    """
    NIC-empanelled SMS gateway client.
    Supports Unicode (UCS-2) for Telugu.
    """
    BASE_URL = settings.SMS_GATEWAY_URL
    API_KEY = settings.SMS_GATEWAY_API_KEY
    SENDER_ID = settings.SMS_SENDER_ID

    def send(self, to: str, body: str, template_id: str = None) -> dict:
        payload = {
            'apikey': self.API_KEY,
            'sender': self.SENDER_ID,
            'to': f'+91{to}',
            'message': body,
            'unicode': '1',   # Enable UCS-2 for Telugu Unicode
        }
        if template_id:
            payload['template_id'] = template_id  # DLT template ID

        try:
            resp = requests.post(
                f'{self.BASE_URL}/send/',
                json=payload,
                timeout=(5, 10)   # (connect_timeout, read_timeout)
            )
            resp.raise_for_status()
            result = resp.json()
            return {
                'accepted': result.get('status') == 'success',
                'gateway_message_id': result.get('message_id'),
            }
        except requests.exceptions.Timeout:
            logger.error('SMS gateway timeout for recipient %s', to[-4:])
            return {'accepted': False, 'error': 'TIMEOUT'}
        except requests.exceptions.RequestException as e:
            logger.error('SMS gateway error: %s', str(e))
            return {'accepted': False, 'error': str(e)}

    def build_patient_sms(self, referral) -> str:
        """Build bilingual (Telugu + English) patient SMS."""
        f = referral.receiving_facility
        r = referral
        # Telugu portion
        telugu = (
            f"ప్రియమైన {r.patient.full_name},\n"
            f"రెఫెరల్ ID: {r.referral_id}\n"
            f"ఆసుపత్రి: {f.facility_name}\n"
            f"విభాగం: {r.required_specialty.specialty_name}\n"
            f"చిరునామా: {f.address[:80]}\n"
            f"సంప్రదించండి: {f.contact_number}\n"
        )
        # English portion
        english = (
            f"Dear {r.patient.full_name}, "
            f"Ref ID: {r.referral_id}. "
            f"Hospital: {f.facility_name}. "
            f"Dept: {r.required_specialty.specialty_name}. "
            f"Addr: {f.address[:60]}. "
            f"Contact: {f.contact_number}. "
            f"Urgency: {r.urgency}. "
            f"Govt of Telangana-DHRS"
        )
        return f"{telugu}\n---\n{english}"
```

### 12.2 108 Ambulance API Integration

```python
# apps/ambulance/services.py

import requests
import hmac, hashlib
from django.conf import settings
import logging

logger = logging.getLogger('dhrs.ambulance')

class AmbulanceAPIClient:

    BASE_URL = settings.AMBULANCE_API_URL
    API_KEY = settings.AMBULANCE_API_KEY

    def request_dispatch(self, referral) -> dict:
        ref_fac = referral.referring_facility
        recv_fac = referral.receiving_facility

        payload = {
            'referral_id': referral.referral_id,
            'patient_name': referral.patient.full_name,
            'pickup': {
                'latitude': ref_fac.gps_location.y,
                'longitude': ref_fac.gps_location.x,
                'address': ref_fac.address,
            },
            'destination': {
                'latitude': recv_fac.gps_location.y,
                'longitude': recv_fac.gps_location.x,
                'address': recv_fac.address,
            },
            'contact_number': ref_fac.contact_number,
            'urgency': referral.urgency,
        }

        try:
            resp = requests.post(
                f'{self.BASE_URL}/dispatch/',
                json=payload,
                headers={'Authorization': f'Bearer {self.API_KEY}'},
                timeout=(10, 15)
            )
            resp.raise_for_status()
            return {'success': True, 'dispatch_id': resp.json().get('dispatch_id')}
        except requests.exceptions.RequestException as e:
            logger.error('108 API error: %s', str(e))
            return {'success': False, 'error': str(e)}


def verify_webhook_signature(request) -> bool:
    """Validate HMAC signature on incoming 108 callback webhook."""
    received_sig = request.headers.get('X-DHRS-Signature', '')
    body = request.body
    expected_sig = hmac.new(
        settings.AMBULANCE_WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(received_sig, expected_sig)
```

### 12.3 eSanjeevani Integration

```python
# apps/teleconsult/views.py

from django.shortcuts import redirect
from django.conf import settings
import urllib.parse

def initiate_teleconsult(request, patient_id):
    """Build eSanjeevani deep link and redirect."""
    patient = get_object_or_404(Patient, pk=patient_id)

    # Build query params for pre-filling eSanjeevani (if API supports)
    params = {
        'source': 'DHRS',
        'patient_name': patient.full_name,
        'dob': patient.date_of_birth.isoformat(),
        'return_url': request.build_absolute_uri(f'/teleconsult/outcome/{patient_id}/'),
    }
    deep_link = f"{settings.ESANJEEVANI_URL}/doctor/?{urllib.parse.urlencode(params)}"

    # Store session data for outcome recording
    request.session['teleconsult_patient_id'] = str(patient_id)
    request.session['teleconsult_started_at'] = timezone.now().isoformat()

    return redirect(deep_link)  # Opens eSanjeevani in same or new tab
```

---

## 13. Security Design

### 13.1 Authentication Flow (Detailed)

```
Client                      Django API                    Redis
  │                              │                           │
  │──POST /api/v1/auth/otp/──────▶│                           │
  │   { "mobile": "9876543210" }  │                           │
  │                              │── validate mobile ────────│
  │                              │── check rate limit key ───▶│
  │                              │   key: otp:rate:9876...    │
  │                              │   TTL: 3600s; max: 3 ─────│
  │                              │                           │
  │                              │── generate OTP (6 digits) │
  │                              │── hash OTP (SHA-256) ─────│
  │                              │── store in Redis ─────────▶│
  │                              │   key: otp:val:9876...    │
  │                              │   value: {hash, expiry,   │
  │                              │           attempts: 0}    │
  │                              │   TTL: 300s ──────────────│
  │                              │                           │
  │                              │── dispatch SMS (async) ───│
  │◀─ 200 { "otp_sent": true } ──│                           │
  │                              │                           │
  │──POST /api/v1/auth/otp/verify/▶│                           │
  │   { "mobile": "...",          │                           │
  │     "otp": "123456" }         │                           │
  │                              │── fetch OTP record ───────▶│
  │                              │◀─ { hash, expiry, attempts}│
  │                              │── verify: hash match?      │
  │                              │── verify: not expired?     │
  │                              │── verify: attempts < 3?    │
  │                              │                           │
  │                              │── create Django session ──│
  │                              │── store session in Redis  │
  │                              │   (HTTP-only, Secure,     │
  │                              │    SameSite=Strict)       │
  │◀─ 200 + Set-Cookie: sessionid│                           │
  │                              │                           │
```

### 13.2 Aadhaar Field-Level Encryption

```python
# apps/patients/services.py

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings
import base64, os

def encrypt_aadhaar(plaintext: str) -> bytes:
    """AES-256-GCM encryption with random nonce."""
    key = settings.AADHAAR_ENCRYPTION_KEY  # 32-byte key from environment
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # 96-bit random nonce
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    # Store: nonce (12 bytes) + ciphertext
    return nonce + ciphertext

def decrypt_aadhaar(ciphertext_bytes: bytes) -> str:
    """Decrypt Aadhaar for display (masked) or verification."""
    key = settings.AADHAAR_ENCRYPTION_KEY
    aesgcm = AESGCM(key)
    nonce = ciphertext_bytes[:12]
    ciphertext = ciphertext_bytes[12:]
    return aesgcm.decrypt(nonce, ciphertext, None).decode()

def mask_aadhaar(aadhaar: str) -> str:
    """Return XXXX-XXXX-1234 format."""
    return f"XXXX-XXXX-{aadhaar[-4:]}"

def hash_mobile(mobile: str) -> str:
    """SHA-256 hash for mobile number storage."""
    import hashlib
    return hashlib.sha256(mobile.encode()).hexdigest()
```

### 13.3 File Upload Security

```python
# apps/referrals/services.py

import magic   # python-magic for MIME type detection
import subprocess

ALLOWED_MIME_TYPES = {
    'image/jpeg', 'image/png', 'application/pdf'
}

def validate_and_store_attachment(uploaded_file, referral_id):
    # 1. Check file size
    if uploaded_file.size > 10 * 1024 * 1024:
        raise ValidationError("File size exceeds 10 MB limit.")

    # 2. Validate MIME type by magic bytes (not file extension)
    file_mime = magic.from_buffer(uploaded_file.read(2048), mime=True)
    uploaded_file.seek(0)
    if file_mime not in ALLOWED_MIME_TYPES:
        raise ValidationError(f"File type {file_mime} is not permitted.")

    # 3. Virus scan via ClamAV
    uploaded_file.seek(0)
    scan_result = subprocess.run(
        ['clamscan', '--stdout', '-'],
        input=uploaded_file.read(),
        capture_output=True,
        timeout=30
    )
    if scan_result.returncode != 0:
        raise ValidationError("File failed virus scan. Upload rejected.")

    # 4. Store in isolated object store bucket (not web-accessible directly)
    uploaded_file.seek(0)
    object_key = f"attachments/{referral_id}/{uuid4()}"
    s3_client.put_object(
        Bucket=settings.ATTACHMENTS_BUCKET,
        Key=object_key,
        Body=uploaded_file,
        ContentType=file_mime,
        ServerSideEncryption='AES256'
    )
    return object_key


def get_attachment_signed_url(object_key: str) -> str:
    """Generate a time-limited pre-signed URL (30 minutes) for file download."""
    return s3_client.generate_presigned_url(
        'get_object',
        Params={'Bucket': settings.ATTACHMENTS_BUCKET, 'Key': object_key},
        ExpiresIn=1800  # 30 minutes
    )
```

### 13.4 Content Security Policy

```nginx
# nginx/conf.d/dhrs.conf — security headers

add_header Content-Security-Policy
  "default-src 'self';
   script-src 'self';
   style-src 'self';
   font-src 'self';
   img-src 'self' data:;
   connect-src 'self';
   frame-ancestors 'none';"
  always;

add_header X-Frame-Options "DENY" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header Permissions-Policy "geolocation=(), camera=(), microphone=()" always;
```

---

## 14. Deployment Architecture

### 14.1 Docker Compose (Production)

```yaml
# docker-compose.prod.yml

version: '3.9'

services:

  nginx:
    image: nginx:1.24-alpine
    ports:
      - "443:443"
      - "80:80"
    volumes:
      - ./nginx/conf.d:/etc/nginx/conf.d:ro
      - ./nginx/certs:/etc/nginx/certs:ro
      - static_volume:/app/static:ro
    depends_on: [web]
    restart: unless-stopped

  web:
    build:
      context: .
      dockerfile: Dockerfile
      target: production
    command: gunicorn dhrs.wsgi:application
             --workers 4
             --worker-class gthread
             --threads 2
             --timeout 60
             --bind 0.0.0.0:8000
             --access-logfile -
             --error-logfile -
    volumes:
      - static_volume:/app/static
    env_file: .env.production
    depends_on: [db, redis]
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health/"]
      interval: 30s
      timeout: 10s
      retries: 3

  worker:
    build:
      context: .
      dockerfile: Dockerfile
      target: production
    command: celery -A dhrs worker
             --loglevel=info
             --concurrency=4
             --queues=default,notifications,sms,ambulance
    env_file: .env.production
    depends_on: [db, redis]
    restart: unless-stopped

  beat:
    build:
      context: .
      dockerfile: Dockerfile
      target: production
    command: celery -A dhrs beat
             --loglevel=info
             --scheduler django_celery_beat.schedulers:DatabaseScheduler
    env_file: .env.production
    depends_on: [db, redis]
    restart: unless-stopped

  db:
    image: postgis/postgis:15-3.3-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    env_file: .env.production
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD} --appendonly yes
    volumes:
      - redis_data:/data
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
  static_volume:
```

### 14.2 Dockerfile

```dockerfile
# Dockerfile

FROM python:3.11-slim as base

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    libmagic1 \
    clamav \
    clamav-daemon \
    gdal-bin \
    libgdal-dev \
    libgeos-dev \
    weasyprint \
    && rm -rf /var/lib/apt/lists/*

COPY requirements/base.txt requirements/base.txt
RUN pip install -r requirements/base.txt

FROM base as production
COPY requirements/production.txt requirements/production.txt
RUN pip install -r requirements/production.txt

COPY . .
RUN python manage.py collectstatic --noinput --settings=dhrs.settings.production

# Create non-root user for security
RUN useradd -m -u 1000 dhrsapp && chown -R dhrsapp:dhrsapp /app
USER dhrsapp

EXPOSE 8000
```

### 14.3 Environment Variables (.env.production)

```bash
# Application
SECRET_KEY=<64-char random string>
DEBUG=False
ALLOWED_HOSTS=dhrs.telangana.gov.in
DJANGO_SETTINGS_MODULE=dhrs.settings.production

# Database
DATABASE_URL=postgres://dhrs_user:password@db:5432/dhrs_db
DATABASE_REPLICA_URL=postgres://dhrs_ro:password@db-replica:5432/dhrs_db

# Redis
REDIS_URL=redis://:password@redis:6379/0
REDIS_SESSION_URL=redis://:password@redis:6379/1

# Object Store (NIC MeghRaj S3-compatible)
AWS_ACCESS_KEY_ID=<nic_access_key>
AWS_SECRET_ACCESS_KEY=<nic_secret>
AWS_S3_ENDPOINT_URL=https://objectstore.nic.in
AWS_STORAGE_BUCKET_NAME=dhrs-referral-pdfs
ATTACHMENTS_BUCKET=dhrs-attachments

# Encryption
AADHAAR_ENCRYPTION_KEY=<32-byte AES key, hex-encoded>

# SMS Gateway
SMS_GATEWAY_URL=https://sms.nic.in/api
SMS_GATEWAY_API_KEY=<api_key>
SMS_SENDER_ID=TGDHRS

# 108 Ambulance
AMBULANCE_API_URL=https://api.108telangana.in/v1
AMBULANCE_API_KEY=<api_key>
AMBULANCE_WEBHOOK_SECRET=<shared_secret>

# eSanjeevani
ESANJEEVANI_URL=https://esanjeevani.mohfw.gov.in

# Security
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
HSTS_SECONDS=31536000
```

---

## 15. DevOps and CI/CD Pipeline

### 15.1 Git Branching Strategy

```
main ──────────────────────────────────────────────►  (production)
  │
  ├── develop ──────────────────────────────────────►  (staging)
  │     │
  │     ├── feature/facility-finder
  │     ├── feature/referral-pdf
  │     └── fix/otp-rate-limit
  │
  └── hotfix/* ──────────────────────────────────────► (emergency fix to main)
```

### 15.2 CI Pipeline (GitHub Actions / NIC GitLab CI)

```yaml
# .github/workflows/ci.yml

name: DHRS CI

on:
  push:
    branches: [develop, main]
  pull_request:
    branches: [develop]

jobs:

  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgis/postgis:15-3.3-alpine
        env:
          POSTGRES_DB: dhrs_test
          POSTGRES_USER: dhrs
          POSTGRES_PASSWORD: test
        ports: ['5432:5432']
      redis:
        image: redis:7-alpine
        ports: ['6379:6379']

    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -r requirements/test.txt
      - run: black --check .
      - run: flake8 .
      - run: isort --check-only .
      - run: pytest --cov=apps --cov-report=xml --cov-fail-under=80
        env:
          DATABASE_URL: postgres://dhrs:test@localhost:5432/dhrs_test
          REDIS_URL: redis://localhost:6379/0
          DJANGO_SETTINGS_MODULE: dhrs.settings.test
          SECRET_KEY: test-secret-key
          AADHAAR_ENCRYPTION_KEY: 0000000000000000000000000000000000000000000000000000000000000000

  build:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main' || github.ref == 'refs/heads/develop'
    steps:
      - uses: actions/checkout@v4
      - run: docker build --target production -t dhrs:${{ github.sha }} .
      - run: docker push nic-registry.gov.in/dhrs:${{ github.sha }}

  deploy-staging:
    needs: build
    if: github.ref == 'refs/heads/develop'
    runs-on: ubuntu-latest
    steps:
      - run: ssh deploy@staging.dhrs.telangana.gov.in
               "cd /opt/dhrs && git pull && docker-compose -f docker-compose.prod.yml up -d --build"

  deploy-production:
    needs: build
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production    # Requires manual approval in GitHub
    steps:
      - run: ssh deploy@dhrs.telangana.gov.in
               "cd /opt/dhrs && git pull && docker-compose -f docker-compose.prod.yml up -d --build --no-downtime"
```

### 15.3 Database Migration Strategy

```bash
# Deployment runbook — executed before starting new app containers

# 1. Run migrations on the new container (safe: Django migrations are idempotent)
docker-compose run --rm web python manage.py migrate --settings=dhrs.settings.production

# 2. Check for any pending migrations (should be zero)
docker-compose run --rm web python manage.py showmigrations --settings=dhrs.settings.production

# 3. Start app containers with rolling update (via load balancer)
docker-compose up -d --no-deps --scale web=2 web
# Wait for health checks to pass on new instances
# Load balancer drains old instances
docker-compose up -d --no-deps --scale web=1 web
```

---

## 16. Monitoring, Logging, and Observability

### 16.1 Structured Logging

All application logs are written as structured JSON to stdout, captured by the container runtime, and forwarded to NIC's log aggregation system.

```python
# dhrs/settings/production.py — Logging config

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(asctime)s %(name)s %(levelname)s %(message)s '
                      '%(request_id)s %(user_id)s %(facility_id)s',
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
        }
    },
    'loggers': {
        'dhrs': {'handlers': ['console'], 'level': 'INFO', 'propagate': False},
        'django': {'handlers': ['console'], 'level': 'WARNING'},
        'celery': {'handlers': ['console'], 'level': 'INFO'},
    }
}
```

### 16.2 Health Check Endpoint

```python
# apps/administration/views.py

from django.http import JsonResponse
from django.db import connections
import redis as redis_lib

def health_check(request):
    checks = {}

    # DB connectivity
    try:
        connections['default'].cursor().execute('SELECT 1')
        checks['database'] = 'ok'
    except Exception as e:
        checks['database'] = f'error: {str(e)}'

    # Redis connectivity
    try:
        r = redis_lib.from_url(settings.REDIS_URL)
        r.ping()
        checks['redis'] = 'ok'
    except Exception as e:
        checks['redis'] = f'error: {str(e)}'

    # SMS gateway reachability (lightweight HEAD request)
    try:
        resp = requests.head(settings.SMS_GATEWAY_URL, timeout=3)
        checks['sms_gateway'] = 'ok' if resp.status_code < 500 else 'degraded'
    except Exception:
        checks['sms_gateway'] = 'unreachable'

    overall = 'ok' if all(v == 'ok' for v in checks.values()) else 'degraded'
    status_code = 200 if overall == 'ok' else 503

    return JsonResponse({'status': overall, 'checks': checks}, status=status_code)
```

### 16.3 Key Metrics to Monitor

| Metric | Alert Threshold | Description |
|--------|-----------------|-------------|
| HTTP 5xx error rate | > 1% of requests over 5 min | Application errors |
| HTTP response time (p95) | > 5 seconds | Performance degradation |
| Celery queue depth (notifications) | > 500 pending tasks | Notification backlog |
| PostgreSQL connections | > 80% of max_connections | Connection pool saturation |
| Redis memory usage | > 80% of max memory | Cache eviction risk |
| Referral creation rate | Sudden drop to 0 (off-hours exception) | Application unavailable |
| SMS delivery failure rate | > 10% of sends | Gateway issue |
| Disk usage (object store) | > 80% | Storage capacity |
| Celery Beat last heartbeat | > 10 minutes ago | Scheduled tasks not running |

### 16.4 Application Performance Monitoring (APM)

If an NIC-approved APM tool is available (e.g., Elastic APM or equivalent):
- Instrument Django with APM agent to trace request lifecycle
- Track slow database queries (> 500ms threshold)
- Track Celery task execution times
- Alert on Facility Finder queries exceeding 3-second threshold

---

## 17. Disaster Recovery and Backup

### 17.1 Backup Strategy

| Data | Backup Method | Frequency | Retention | Recovery Target |
|------|--------------|-----------|-----------|-----------------|
| PostgreSQL primary | pg_dump + WAL streaming to NIC backup store | Continuous WAL + daily full dump | 30 days daily, 12 months monthly | RPO: 24h, RTO: 4h |
| Redis | RDB snapshot + AOF | Every 5 minutes | 7 days | RPO: 5 min, RTO: 30 min |
| Object Store (PDFs, attachments) | NIC cross-AZ replication | Continuous | Permanent (10-year retention) | RPO: Near-zero, RTO: 1h |
| Application code | Git repository (NIC GitLab) | On every push | Permanent | RTO: 1h (re-deploy) |
| Environment config | Encrypted vault (NIC Secret Manager) | On every change | Versioned | RTO: 30 min |

### 17.2 Recovery Procedure (Database)

```bash
# Point-in-time recovery procedure (30-minute runbook)

# Step 1: Stop application containers
docker-compose stop web worker

# Step 2: Restore from latest daily dump
pg_restore -h db -U dhrs_user -d dhrs_db_restore \
  /backup/dhrs_daily_$(date +%Y%m%d).dump

# Step 3: Apply WAL logs up to target time
pg_waldump ... # (NIC DBA procedure)

# Step 4: Rename databases and restart
# Step 5: Validate data integrity with test queries
# Step 6: Restart application containers
docker-compose up -d
```

### 17.3 Data Integrity After Recovery

After any recovery, the following automated checks run:

```python
# management/commands/verify_data_integrity.py

class Command(BaseCommand):
    help = 'Post-recovery data integrity checks'

    def handle(self, *args, **options):
        # 1. All referrals have a corresponding status log entry
        orphan_referrals = Referral.objects.exclude(
            referral_id__in=ReferralStatusLog.objects.values('referral_id')
        ).count()

        # 2. No referral sequences have gaps > 100 (indicates possible data loss)
        # 3. All active facilities have at least one specialty
        # 4. Referral count by facility matches expected daily volumes
        # 5. No terminal-status referrals have later status transitions
        self.stdout.write(f"Integrity check: orphan_referrals={orphan_referrals}")
```

---

## 18. Design Decisions and Trade-offs

| Decision | Option Chosen | Alternative Considered | Reason for Choice |
|----------|--------------|----------------------|-------------------|
| **Architecture** | Modular monolith | Microservices | Simpler ops; NIC MeghRaj has limited container orchestration maturity; sufficient for scale; faster to build |
| **Frontend** | Server-side rendering + HTMX | React SPA | Works better on 2G/low-end Android; no JS build pipeline; simpler for government developer handover; pages load faster |
| **Distance calculation** | PostGIS `ST_Distance` in DB | Haversine in Python | DB-side is faster (index-assisted); eliminates need to load all facilities into Python memory |
| **OTP storage** | Redis with TTL | Database with expiry column | Redis TTL is automatic cleanup; much faster lookup; suitable for 300-second validity window |
| **PDF generation** | WeasyPrint (server-side) | Client-side print CSS / Puppeteer | Server-side is reliable across all browsers; supports Telugu Unicode natively; no browser dependency |
| **Session storage** | Redis | Django DB sessions | Redis sessions are faster; automatic TTL without cleanup jobs; scales better under load |
| **Mobile number storage** | SHA-256 hash (lookup); masked display | Plaintext; encrypted | Hash prevents PII exposure in DB while allowing exact-match lookup; no decryption needed for auth |
| **Offline approach** | PWA + Background Sync | Native app | No installation required; works in any browser; avoids Android Play Store approval delays for government apps |
| **Celery broker** | Redis | RabbitMQ | Redis already present (session/cache); simpler ops; sufficient for DHRS message volume |
| **Analytics queries** | Direct PostgreSQL aggregations | Separate OLAP / data warehouse | Volume is modest (referrals in tens of thousands/month); PostgreSQL aggregations with read replica is adequate; avoids additional infrastructure |
| **File storage** | NIC Object Storage (S3-compatible) | Local disk | Required for government hosting; enables horizontal app server scaling; durability and replication |
| **Geolocation data** | Mandal centroid table | Live GPS from device | Staff do not want to share device location; mandal-level granularity is sufficient for facility ranking |

---

## 19. Appendices

### Appendix A — Nginx Configuration

```nginx
# nginx/conf.d/dhrs.conf

upstream dhrs_app {
    server web:8000;
    keepalive 32;
}

server {
    listen 80;
    server_name dhrs.telangana.gov.in;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name dhrs.telangana.gov.in;

    ssl_certificate     /etc/nginx/certs/dhrs.crt;
    ssl_certificate_key /etc/nginx/certs/dhrs.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_ciphers         ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    ssl_session_cache   shared:SSL:10m;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; frame-ancestors 'none';" always;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=otp_limit:10m rate=3r/m;
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/m;

    location /api/v1/auth/otp/ {
        limit_req zone=otp_limit burst=3 nodelay;
        proxy_pass http://dhrs_app;
    }

    location /api/ {
        limit_req zone=api_limit burst=20 nodelay;
        proxy_pass http://dhrs_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /app/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
        gzip_static on;
    }

    location / {
        proxy_pass http://dhrs_app;
        proxy_set_header Host $host;
        proxy_read_timeout 60s;
    }

    # Webhook endpoint — only allow from 108 API IP range
    location /api/v1/webhooks/ambulance/ {
        allow 203.0.113.0/24;   # Replace with actual GVK EMRI IP range
        deny all;
        proxy_pass http://dhrs_app;
    }
}
```

### Appendix B — Key Python Dependencies

```
# requirements/base.txt
Django==4.2.13
djangorestframework==3.14.0
django-cors-headers==4.3.0
psycopg2-binary==2.9.9
django.contrib.gis (included in Django)
redis==5.0.1
celery==5.3.6
django-celery-beat==2.6.0
WeasyPrint==60.2
qrcode[pil]==7.4.2
Pillow==10.2.0
boto3==1.34.0
python-magic==0.4.27
cryptography==42.0.0
python-decouple==3.8
requests==2.31.0
django-htmx==1.17.3

# requirements/production.txt
gunicorn==21.2.0
python-json-logger==2.0.7
sentry-sdk[django]==1.40.0  # If NIC-approved error tracking available
```

### Appendix C — Referral State Machine Implementation

```python
# apps/referrals/services.py

ALLOWED_TRANSITIONS = {
    'CREATED':        {'ACKNOWLEDGED', 'CANCELLED'},
    'ACKNOWLEDGED':   {'ACCEPTED', 'DEFERRED', 'REDIRECTED', 'CANCELLED'},
    'ACCEPTED':       {'PATIENT_ARRIVED', 'CANCELLED', 'EXPIRED'},
    'PATIENT_ARRIVED':{'OUTCOME_RECORDED'},
    'DEFERRED':       set(),   # Terminal from DHRS perspective
    'REDIRECTED':     set(),   # Terminal
    'OUTCOME_RECORDED': set(), # Terminal
    'CANCELLED':      set(),   # Terminal
    'EXPIRED':        set(),   # Terminal
}

class ReferralService:

    @staticmethod
    def transition_status(referral, new_status: str,
                          changed_by_user=None, changed_by_system=False,
                          notes: str = None):
        current = referral.current_status
        if new_status not in ALLOWED_TRANSITIONS.get(current, set()):
            raise InvalidStatusTransitionError(
                f"Cannot transition from {current} to {new_status}"
            )
        referral.current_status = new_status
        referral.save(update_fields=['current_status', 'updated_at'])

        ReferralStatusLog.objects.create(
            referral=referral,
            status=new_status,
            changed_by_user=changed_by_user,
            changed_by_system=changed_by_system,
            notes=notes
        )

        # Dispatch notification event
        dispatch_referral_event(new_status, referral)

        return referral
```

### Appendix D — Document Traceability

| SDD Section | SRS Requirements Addressed |
|-------------|---------------------------|
| Section 3 — Architecture | SRS-NFR-A01–A04, SRS-NFR-S01–S04, SRS-INT-NIC01–03 |
| Section 4 — Technology Stack | SRS-NFR-BR01–03, SRS-NFR-L01–07 |
| Section 5 — Application Design | SRS-NFR-M01–M04 |
| Section 6 — Frontend | SRS-NFR-UX01–09, SRS-NFR-L01–07, SRS-NFR-OFF01–06 |
| Section 7 — API Design | All SRS-AUTH, SRS-FIND, SRS-PAT, SRS-REF, SRS-SMS, SRS-RCV, SRS-AMB, SRS-ESJ |
| Section 8 — Database | All SRS-DAT-01–15 |
| Section 9 — Facility Finder | SRS-FIND-01–13 |
| Section 10 — Offline/PWA | SRS-NFR-OFF01–06 |
| Section 11 — Jobs/Notifications | SRS-NOT-01–06, SRS-REF-13 |
| Section 12 — Integrations | SRS-INT-SMS01–05, SRS-INT-AMB01–04, SRS-INT-ESJ01–03 |
| Section 13 — Security | SRS-NFR-SEC01–10, SRS-NFR-DP01–05 |
| Section 14 — Deployment | SRS-INT-NIC01–03, SRS-NFR-A01–04 |
| Section 15 — DevOps | SRS-NFR-M01–04 |
| Section 16 — Monitoring | SRS-NFR-A01–04, SRS-NFR-M02–03 |
| Section 17 — DR/Backup | SRS-NFR-A04 |

---

*End of Document*

---

*This Solution Design Document is a draft for review by the technical implementation team and the Department of Health, Medical and Family Welfare, Government of Telangana. Technology selections should be validated against NIC MeghRaj's approved software catalogue before finalising. All configuration values (API keys, encryption keys, passwords) shown are placeholders and must be replaced with production secrets managed through NIC's approved secrets management service.*
