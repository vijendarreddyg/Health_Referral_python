# Health Referral Python Implementation Plan

## Objective

Implement the Digital Hospital Referral System backend currently present in
`Health_Referral/dhrs-backend` as a Python service in `Health_Referral_python`,
while preserving API behavior, database semantics, role-based access, background
jobs, integrations, and frontend compatibility.

The TypeScript repository also includes a React frontend. This plan focuses on a
Python backend that can serve the existing frontend with minimal or no frontend
changes.

## Source System Summary

The TypeScript backend is an Express + Prisma service with:

- REST APIs under `/api/v1/*` plus FHIR R4 endpoints under `/fhir/R4`
- PostgreSQL data model managed by Prisma migrations
- OTP login with Redis-backed OTP storage, OTP rate limiting, and JWT blocklist
- Role-based authorization across clinical, facility, district, and state roles
- Referral lifecycle with transactional referral-code generation and status logs
- Facility finder with condition-to-specialty matching, distance ranking, and Redis cache
- Patient registration/search using hashed mobile numbers
- S3-compatible attachment upload/download and Excel facility import
- Redis/BullMQ workers for escalation, PDF generation, notification dispatch, SMS retry, and imports
- PDF generation from an HTML template
- Analytics endpoints for district and state dashboards
- Ambulance, eSanjeevani, notification, admin, and FHIR read endpoints

## Recommended Python Stack

- API framework: FastAPI
- Server: Uvicorn locally, Gunicorn/Uvicorn workers in production
- Validation: Pydantic v2
- ORM: SQLAlchemy 2.x async
- Migrations: Alembic
- Database: PostgreSQL
- Cache/session/OTP: Redis
- Jobs: Celery with Redis broker/result backend
- Storage: boto3 for S3-compatible object storage
- Excel import: openpyxl
- Templates: Jinja2
- PDF: Playwright or WeasyPrint; prefer Playwright if Telugu/font rendering must match the Node/Puppeteer output
- Auth: PyJWT or python-jose, passlib only if password auth is ever added
- Testing: pytest, pytest-asyncio, httpx AsyncClient, testcontainers or docker-compose services
- Quality: ruff, mypy, black or ruff format

## Proposed Project Structure

```text
Health_Referral_python/
  app/
    main.py
    api/
      deps.py
      routers/
        admin.py
        ambulance.py
        analytics.py
        attachments.py
        auth.py
        esanjeevani.py
        facilities.py
        fhir.py
        imports.py
        notifications.py
        patients.py
        referrals.py
    core/
      config.py
      errors.py
      logging.py
      security.py
      rbac.py
      redis.py
      storage.py
    db/
      base.py
      session.py
      migrations/
    models/
      admin.py
      ambulance.py
      audit.py
      facility.py
      notification.py
      patient.py
      referral.py
      sms.py
      teleconsult.py
      user.py
    schemas/
      admin.py
      ambulance.py
      attachments.py
      auth.py
      facilities.py
      imports.py
      notifications.py
      patients.py
      referrals.py
    services/
      admin_service.py
      ambulance_service.py
      analytics_service.py
      attachment_service.py
      auth_service.py
      escalation_service.py
      esanjeevani_service.py
      facility_service.py
      fhir_service.py
      import_service.py
      notification_service.py
      patient_service.py
      pdf_service.py
      referral_service.py
      sms_service.py
    tasks/
      celery_app.py
      escalation_tasks.py
      import_tasks.py
      notification_tasks.py
      pdf_tasks.py
      sms_retry_tasks.py
    templates/
      referral.html
  tests/
  alembic.ini
  Dockerfile
  docker-compose.yml
  pyproject.toml
  README.md
```

## Domain Model Mapping

Port the Prisma schema to SQLAlchemy with the same table names and field names
where practical. Preserve enum values exactly because the frontend and tests
expect these strings.

Core enums:

- `Role`: `ANM_ASHA`, `MEDICAL_OFFICER`, `SPECIALIST`, `COUNTER_STAFF`,
  `FACILITY_DATA_ADMIN`, `MEDICAL_SUPERINTENDENT`, `DISTRICT_HEALTH_OFFICER`,
  `DISTRICT_ADMIN`, `STATE_ADMIN`
- `FacilityTier`: `SC`, `PHC`, `CHC`, `SDH`, `DH`, `MH`
- `ReferralUrgency`: `ROUTINE`, `URGENT`, `EMERGENCY`
- `ReferralStatus`: `CREATED`, `ACKNOWLEDGED`, `ACCEPTED`, `DEFERRED`,
  `REDIRECTED`, `PATIENT_ARRIVED`, `OUTCOME_RECORDED`
- `OutcomeType`, `SmsStatus`, `SmsType`, `AmbulanceStatus`, `ImportStatus`,
  `Sex`, `NotificationType`

Tables to implement:

- Users: `User`
- Facilities/reference: `Facility`, `Specialty`, `FacilitySpecialty`,
  `FacilityAvailability`, `ConditionSpecialtyMap`, `MandalGps`,
  `DistrictAdjacency`
- Patients/referrals: `Patient`, `Referral`, `ReferralStatusLog`,
  `ReferralOutcome`, `ReferralAttachment`, `ReferralSequence`
- Operational records: `SmsLog`, `AmbulanceRequest`, `TeleconsultSession`,
  `Notification`, `ImportLog`, `AuditLog`

Database-critical behavior:

- Use UUID primary keys.
- Preserve unique constraints for mobile hashes, facility codes, referral codes,
  client-generated referral IDs, and `(facilityCode, year)` referral sequences.
- Preserve all useful indexes from Prisma.
- Implement referral code generation transactionally with PostgreSQL
  `INSERT ... ON CONFLICT ... DO UPDATE ... RETURNING`.
- Store raw mobile numbers nowhere; persist hashes and last-four values only.

## API Parity Matrix

Implement endpoints with the same paths and response envelope conventions as the
TypeScript backend so the existing frontend services continue to work.

### Health

- `GET /health`
  - Return `{status, version, timestamp}`.

### Auth

- `POST /api/v1/auth/request-otp`
  - Validate mobile format.
  - Ensure registered active mobile.
  - Enforce Redis rate limit: default 3 requests/hour.
  - Store OTP in Redis for default 300 seconds.
  - Return `{message: "OTP sent", expiresInSeconds}`.
- `POST /api/v1/auth/verify-otp`
  - Verify and consume OTP.
  - Return JWT and user details including role, facility, and district context.
- `POST /api/v1/auth/logout`
  - Add JWT `jti` to Redis blocklist until expiry.
- `GET /api/v1/auth/me`
  - Return authenticated user.

### Facilities

- `GET /api/v1/facilities/conditions`
- `GET /api/v1/facilities/mandals`
- `GET /api/v1/facilities/search`
  - Inputs: `conditionId`, `mandalCode`, `urgency`.
  - Match active facilities by available specialty.
  - Use Haversine distance from mandal GPS.
  - Sort emergency by nearest facility; otherwise sort by tier priority then distance.
  - Cache finder results in Redis for 5 minutes.
- `GET /api/v1/facilities/{id}`
- `PUT /api/v1/facilities/{id}/availability`
  - Roles: `FACILITY_DATA_ADMIN`, `MEDICAL_SUPERINTENDENT`.
  - Upsert availability and clear facility-finder cache.

### Patients

- `POST /api/v1/patients`
  - Roles: `ANM_ASHA`, `MEDICAL_OFFICER`.
  - Hash mobile if supplied.
  - Return conflict for duplicate mobile hash.
- `GET /api/v1/patients/search`
  - Roles: referral creators plus `COUNTER_STAFF`.
  - Search by mobile, or by name plus Aadhaar last four.
- `GET /api/v1/patients/{id}`
  - Return patient summary plus latest referrals.

### Referrals

- `POST /api/v1/referrals`
  - Roles: `ANM_ASHA`, `MEDICAL_OFFICER`.
  - Creator must have a facility.
  - Validate patient and receiving facility.
  - Support idempotency using `clientGeneratedId`.
  - Generate code like `TS-{facilityCode}-{year}-{sequence8}`.
  - Create initial `CREATED` status log.
  - Schedule escalation, PDF generation, optional SMS, and notification jobs.
- `GET /api/v1/referrals`
  - Role-scoped listing.
  - Creators see outgoing referrals from their facility.
  - Receiving roles and counter staff see incoming referrals to their facility.
  - District/state/admin users may use `facilityId` filter.
  - Support `status`, `urgency`, `page`, `pageSize`.
- `GET /api/v1/referrals/code/{code}`
- `GET /api/v1/referrals/{id}`
- `PATCH /api/v1/referrals/{id}/status`
  - Receiving facility only.
  - Enforce transitions:
    - `CREATED -> ACKNOWLEDGED`
    - `ACKNOWLEDGED -> ACCEPTED | DEFERRED | REDIRECTED`
    - `ACCEPTED -> PATIENT_ARRIVED`
    - `PATIENT_ARRIVED -> OUTCOME_RECORDED`
  - Enforce role restrictions:
    - `ACKNOWLEDGED`: `SPECIALIST`, `MEDICAL_SUPERINTENDENT`, `COUNTER_STAFF`
    - `ACCEPTED`, `DEFERRED`, `REDIRECTED`: `SPECIALIST`, `MEDICAL_SUPERINTENDENT`
    - `PATIENT_ARRIVED`: `COUNTER_STAFF`, `SPECIALIST`, `MEDICAL_SUPERINTENDENT`
  - Cancel escalation after `ACKNOWLEDGED` or `ACCEPTED`.
  - Write status log and enqueue notifications.
- `POST /api/v1/referrals/{id}/outcome`
  - Roles: `SPECIALIST`, `MEDICAL_SUPERINTENDENT`.
  - Allowed only from `PATIENT_ARRIVED`.
  - Transactionally set referral to `OUTCOME_RECORDED` and create outcome.
- `GET /api/v1/referrals/{id}/pdf`
  - Return generated PDF if available; optionally generate on demand if missing.

### Attachments

Mounted under `/api/v1/referrals/{referralId}/attachments`.

- `POST /presign`
  - Return pre-signed S3 PUT URL and object key.
- `POST /confirm`
  - Persist attachment metadata after upload.
- `GET /`
  - Return attachment metadata with fresh download URLs.
- `DELETE /{attachmentId}`
  - Creator roles only.

### Ambulance

Mounted under `/api/v1/referrals/{referralId}/ambulance` plus webhook path.

- `POST /request`
- `GET /status`
- `POST /api/v1/ambulance/webhook`
  - Verify `x-emri-secret`.
  - Accept `DISPATCHED`, `EN_ROUTE`, `ARRIVED`, `FAILED`.

### eSanjeevani

- `POST /api/v1/esanjeevani/launch`
- `PATCH /api/v1/esanjeevani/sessions/{sessionId}/outcome`

### Imports

- `POST /api/v1/imports/facilities`
  - Accept `.xlsx` and `.xls`, max 5 MB.
  - `validateOnly=true` returns row validation errors without import.
  - Persist import log and queue import worker.
- `GET /api/v1/imports/{importLogId}/status`
- `GET /api/v1/imports/template`

### Analytics

- `GET /api/v1/analytics/district`
  - Roles: `DISTRICT_HEALTH_OFFICER`, `DISTRICT_ADMIN`, `STATE_ADMIN`.
  - Cache for 5 minutes.
- `GET /api/v1/analytics/state`
  - Role: `STATE_ADMIN`.
  - Cache for 15 minutes.

### Admin

- `GET /api/v1/admin/users`
- `POST /api/v1/admin/users`
- `PATCH /api/v1/admin/users/{userId}`
- `DELETE /api/v1/admin/users/{userId}`
- `GET /api/v1/admin/facilities`

### Notifications

- `GET /api/v1/notifications/stream`
  - Server-sent events.
- `GET /api/v1/notifications`
- `PATCH /api/v1/notifications/{id}/read`
- `POST /api/v1/notifications/read-all`

### FHIR R4

- `GET /fhir/R4/ServiceRequest/{id}`
- `GET /fhir/R4/Patient/{id}`
- `GET /fhir/R4/Organization/{id}`
- `GET /fhir/R4/Encounter/{referralId}`
- `GET /fhir/R4/metadata`

Use `application/fhir+json` responses and FHIR `OperationOutcome` for not-found
FHIR resources.

## Cross-Cutting Implementation

### Authentication and Authorization

- Normalize mobile by stripping non-digits and removing leading country code `91`.
- Hash normalized mobile with `MOBILE_HASH_SALT`.
- Mask mobiles with only the last four visible.
- JWT payload should include user id, name, role, facility id, district, and `jti`.
- Middleware/dependencies:
  - `get_current_user`
  - `require_roles([...])`
  - facility scope checks in service layer where the rule depends on the entity.

### Error Handling

Return TypeScript-compatible error envelopes:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "..."
  }
}
```

Map expected errors:

- 400 validation
- 401 unauthenticated or invalid OTP/token
- 403 forbidden or inactive account
- 404 missing domain entity
- 409 duplicate/conflict
- 422 invalid business state/transition
- 429 OTP/rate limit
- 500 unexpected error with generic public message

### Logging and Audit

- Add structured logging with request IDs.
- Redact authorization and cookie headers.
- Add audit dependency/helper for mutation routes:
  - patient registration
  - referral create/status/outcome
  - availability update
  - attachment upload/delete
  - facility import
  - ambulance request
  - admin user changes

### Rate Limiting

- Implement global `/api` rate limit equivalent.
- Implement stricter auth/OTP rate limits.
- Store rate counters in Redis so limits work across workers/instances.

## Background Job Mapping

Replace BullMQ workers with Celery tasks:

- `escalation`
  - Scheduled according to urgency SLA.
  - If referral is still `CREATED`, create escalation notifications and audit log.
- `pdf`
  - Render referral template and update `Referral.pdfPath`.
- `notification`
  - Resolve recipients based on notification type and write `Notification` rows.
- `sms-retry`
  - Retry failed SMS sends with backoff.
- `import`
  - Download Excel from S3, parse/validate, batch upsert facilities, update import log.

Celery details:

- Use named queues matching the domain: `escalation`, `pdf`, `notification`,
  `sms-retry`, `import`.
- Preserve retry/backoff intent from BullMQ.
- Store Celery task IDs where the TypeScript system stores job IDs.
- Provide a worker command and beat/scheduler command in Docker Compose.

## Phased Work Plan

### Phase 0: Parity Baseline

Deliverables:

- Freeze TypeScript API contract from routes, schemas, frontend service calls, and tests.
- Create an endpoint checklist in the Python repo.
- Decide whether the Python backend should reuse the existing database schema names exactly or create Python-native names with compatibility migrations.

Acceptance:

- Every TypeScript route has a Python implementation task.
- Known TypeScript quirks are documented before porting. One example seen during inspection: tests mention `mandal` in one place while the Prisma model is `MandalGps`; resolve this in Python as `MandalGps` unless source data requires otherwise.

### Phase 1: Scaffold and Infrastructure

Deliverables:

- FastAPI app with `/health`.
- Settings loaded from environment.
- PostgreSQL, Redis, and S3 config modules.
- Dockerfile and docker-compose with API, PostgreSQL, Redis, Celery worker, and optional Celery beat.
- Ruff/mypy/pytest setup.

Acceptance:

- `GET /health` works locally.
- Tests can boot the app with a test database URL.
- Lint and test commands exist.

### Phase 2: Database Models and Migrations

Deliverables:

- SQLAlchemy models for all Prisma entities.
- Alembic initial migration.
- Seed script for core roles/reference data/facilities if needed.

Acceptance:

- Migration creates PostgreSQL schema successfully.
- Unique constraints and indexes match the TypeScript/Prisma schema.
- Enum values match exactly.

### Phase 3: Auth, RBAC, and Audit Foundation

Deliverables:

- OTP request/verify/logout/me endpoints.
- Redis OTP TTL, rate limits, JWT blocklist.
- Role dependencies and audit helper.
- Mobile hashing/masking utilities.

Acceptance:

- Ported auth tests pass:
  - registered mobile can request OTP
  - unregistered mobile returns `MOBILE_NOT_REGISTERED`
  - invalid OTP and expired OTP return correct errors
  - authenticated `/me` works
  - OTP rate limit enforced

### Phase 4: Facility and Patient APIs

Deliverables:

- Facility reference endpoints, search/ranking, availability upsert.
- Patient registration, search, and detail endpoints.
- Redis cache for facility finder.

Acceptance:

- Facility search returns specialty-matched active facilities.
- Emergency sort is distance-first.
- Non-emergency sort is tier-priority then distance.
- Patient mobile is hashed, not stored raw.
- Creator roles can register patients; unauthorized roles cannot.

### Phase 5: Referral Workflow

Deliverables:

- Referral create/list/detail/code lookup.
- Transactional referral code sequence.
- Idempotent create using `clientGeneratedId`.
- Status transition and role rules.
- Outcome recording.
- Notification/PDF/escalation task enqueue calls.

Acceptance:

- Ported referral workflow tests pass.
- Invalid transitions return `INVALID_TRANSITION`.
- Status logs are written for each transition.
- Creators and receivers see the correct facility-scoped lists.

### Phase 6: Notifications, PDF, and Attachments

Deliverables:

- Notification service and REST endpoints.
- SSE stream endpoint.
- Jinja2 referral template and PDF generation task.
- S3 pre-sign, confirm, list, and delete attachment flows.

Acceptance:

- Referral create can produce `NEW_REFERRAL` notifications.
- Read/read-all notification endpoints update unread counts.
- PDF generation writes a path to referral and download endpoint returns a PDF.
- Attachment metadata is persisted only after confirm.

### Phase 7: Imports and Admin

Deliverables:

- Facility Excel validation and import queue.
- Import status polling.
- Facility template endpoint.
- Admin user list/create/update/deactivate.
- Admin facility list.

Acceptance:

- `validateOnly=true` reports valid/error row counts without changing facilities.
- Import worker marks logs `PROCESSING`, then `COMPLETED` or `FAILED`.
- Admin endpoints enforce district/state admin roles.

### Phase 8: Ambulance, eSanjeevani, FHIR, and Analytics

Deliverables:

- Ambulance request/status/webhook services.
- eSanjeevani launch/outcome services.
- District and state analytics with cache.
- FHIR R4 resource builders and capability statement.

Acceptance:

- Webhook rejects missing/mismatched secret.
- Analytics payloads match frontend dashboard expectations.
- FHIR endpoints return `application/fhir+json` and operation outcomes for missing records.

### Phase 9: Integration Hardening

Deliverables:

- End-to-end smoke test with the existing React frontend pointed at Python API.
- Test fixtures equivalent to the TypeScript `src/tests/helpers.ts`.
- OpenAPI documentation review.
- Deployment guide updates.

Acceptance:

- Existing frontend flows work against Python backend:
  - login
  - find facility
  - register patient
  - create referral
  - incoming referral update
  - record outcome
  - notification read
  - analytics views
- Docker Compose starts all required services.
- CI runs lint, type check, migrations, and tests.

## Suggested Milestones

1. Backend skeleton plus health check.
2. Database schema plus seed data.
3. Auth and RBAC.
4. Facility and patient APIs.
5. Referral workflow MVP.
6. Worker-backed notifications/PDF/escalation.
7. Attachments/imports/admin.
8. Analytics/FHIR/integrations.
9. Frontend parity and deployment readiness.

## Testing Strategy

Port the TypeScript tests first as behavior specs, then add service-level tests
where Python implementation details differ.

Minimum test groups:

- Auth endpoint tests
- Patient registration/search tests
- Facility search/availability tests
- Referral lifecycle tests
- Notification service and endpoints
- Attachment pre-sign/confirm/list/delete tests with mocked S3
- Import validation and worker tests
- Analytics query tests
- FHIR resource builder tests
- Authorization matrix tests for high-risk routes

Use test database transactions or per-test cleanup. Use Redis test namespace
prefixes to avoid cross-test contamination.

## Configuration Reference

Initial environment variables:

- `APP_VERSION`
- `APP_BASE_URL`
- `DATABASE_URL`
- `REDIS_URL`
- `JWT_SECRET`
- `SESSION_TIMEOUT_MINUTES`
- `MOBILE_HASH_SALT`
- `OTP_VALIDITY_SECONDS`
- `OTP_RATE_LIMIT_PER_HOUR`
- `ALLOWED_ORIGINS`
- `S3_ENDPOINT`
- `S3_REGION`
- `S3_BUCKET`
- `S3_ACCESS_KEY`
- `S3_SECRET_KEY`
- `PDF_OUTPUT_DIR`
- `EMRI_WEBHOOK_SECRET`
- `SMS_GATEWAY_URL`
- `SMS_GATEWAY_API_KEY`
- `ESANJEEVANI_BASE_URL`

## Key Risks

- Referral sequence generation must remain atomic under concurrent requests.
- Celery scheduling/cancellation semantics differ from BullMQ; escalation cancel
  behavior needs explicit tests.
- PDF generation may need system fonts for Telugu and browser dependencies in Docker.
- The frontend expects exact route paths and response shapes; small envelope
  differences can break pages.
- Analytics queries use PostgreSQL-specific grouping/date behavior; keep SQL
  explicit where ORM queries become awkward.
- External integrations should be wrapped behind interfaces so tests do not call
  real SMS, S3, ambulance, or eSanjeevani services.

## Definition of Done

The Python implementation is complete when:

- All API routes from the TypeScript backend exist in FastAPI.
- Database schema, constraints, enum values, and indexes match the source system.
- Existing frontend can run against the Python backend.
- Auth, RBAC, referral workflow, facility finder, notifications, PDFs, imports,
  attachments, analytics, ambulance, eSanjeevani, and FHIR behavior are covered by tests.
- Docker Compose can run API, workers, PostgreSQL, and Redis locally.
- Production deployment documentation is updated for the Python service.
