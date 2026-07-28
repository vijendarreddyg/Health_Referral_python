# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Digital Hospital Referral System (DHRS) — a full-stack TypeScript web application for managing patient referrals across Telangana's public health network. Monorepo with two independent packages: `dhrs-backend` and `dhrs-frontend`. No root-level `package.json`; commands must be run from within each package directory.

## Commands

### Backend (`dhrs-backend/`)

```bash
npm run dev            # Dev server with hot reload (tsx watch src/server.ts)
npm run build          # Compile TypeScript to dist/
npm start              # Run compiled production build
npm test               # Integration tests via Jest (--runInBand, sequential)
npm run test:coverage  # Tests with coverage report
npm run lint           # ESLint on src/
npm run typecheck      # Type-check without emitting
```

**Database (Prisma + PostgreSQL):**
```bash
npm run db:migrate      # Apply migrations (production)
npm run db:migrate:dev  # Create + apply new migration (development)
npm run db:generate     # Regenerate Prisma client after schema changes
npm run db:seed         # Seed reference data
npm run db:studio       # Open Prisma Studio GUI
```

### Frontend (`dhrs-frontend/`)

```bash
npm run dev          # Vite dev server
npm run build        # tsc + vite build
npm run preview      # Preview production build locally
npm test             # Vitest single run
npm run test:watch   # Vitest in watch mode
npm run lint         # ESLint on src/
npm run typecheck    # Type-check without emitting
```

## Architecture

### Backend (`dhrs-backend/src/`)

**Entry points:** `server.ts` connects to DB/Redis, registers BullMQ workers, starts Express, and handles graceful shutdown. `app.ts` wires up all middleware (Helmet, CORS, rate limiting, logging) and routes.

**Layer structure:** Routes → Controllers (thin, request/response only) → Services (all business logic) → Prisma ORM. Zod schemas in `src/schemas/` are validated by the `validate` middleware before controllers are reached.

**Error handling:** `AppError` class in `src/lib/errors.ts` with factory helpers (`unauthorized`, `forbidden`, `notFound`, etc.). All async route handlers are wrapped with `asyncHandler` from `src/lib/asyncHandler.ts`. The global error handler in `app.ts` serialises these to `{ error: { code, message, data? } }`.

**Auth:** OTP-based login (no passwords). JWT issued on OTP verification, stored in an `httpOnly` cookie (`dhrs_token`). The `authenticate` middleware validates the JWT and checks a Redis blocklist for revoked sessions. Role enforcement via `requireRoles` middleware. Mobile numbers and Aadhaar stored only as SHA-256 hash + last 4 digits.

**Async queues (BullMQ + Redis):** Five named queues registered in `server.ts` as side-effect imports from `src/workers/`:
- `escalation` — auto-escalates unacknowledged EMERGENCY/URGENT referrals (15 min / 60 min thresholds)
- `sms-retry` — retries failed SMS with exponential backoff (3 attempts, 60 s base)
- `pdf-generation` — async PDF via Puppeteer + Handlebars templates
- `facility-import` — bulk CSV/Excel import
- `notification` — in-app notification delivery

**External integrations:** AWS S3-compatible storage (NIC MeghRaj) for attachments, GVK EMRI API for 108 ambulance dispatch, eSanjeevani (NHA) for teleconsultation, DLT-compliant SMS gateway. FHIR R4 routes live under `/fhir/R4` with their own service.

### Frontend (`dhrs-frontend/src/`)

**Routing:** React Router v6 with lazy-loaded pages in `src/pages/`. Each route is wrapped by a `RoleGuard` component (see `src/utils/roleGuard.tsx`) that enforces the same 9-role model as the backend.

**State:** Zustand `authStore` in `src/stores/authStore.ts` persists user info to `localStorage` — the JWT itself stays in the `httpOnly` cookie only.

**Offline-first PWA:** `vite-plugin-pwa` for service worker, `idb` for IndexedDB, `useOfflineQueue` hook queues mutations when offline and replays on reconnect. `useNetworkStatus` hook and `OfflineBanner` component surface connectivity state.

**i18n:** English + Telugu via i18next. Nearly every user-facing DB model has a `nameTe` / `addressTe` / `chiefComplaintTe` counterpart. Always provide both locale keys when adding new translatable strings.

### Database Schema (Prisma + PostgreSQL)

All IDs are UUID v4. All models have `createdAt`/`updatedAt`.

Key models and relationships:
- **`Facility`** — 6-tier enum: `SC → PHC → CHC → SDH → DH → MH`. Has `FacilitySpecialty` (M2M with availability flag) and `FacilityAvailability` (live bed/ICU/ventilator counts).
- **`Referral`** — core entity. `referralCode` = facility-code + year + sequence (via `ReferralSequence` table for atomic increment). Status state machine with 7 states; every transition is logged in `ReferralStatusLog`. `clientGeneratedId` (client UUID) has a unique constraint for idempotent offline-queue retries.
- **`Patient`** — mobile stored as hash + last 4; Aadhaar as last 4 only; ABHA ID supported.
- **`User`** — mobile stored as hash + last 4; role + facilityId + district.
- **`ConditionSpecialtyMap`** — maps ICD-10 ranges to specialties for auto-routing facility finder.
- **`MandalGps` / `DistrictAdjacency`** — geo data for proximity-based and cross-district facility lookup.
- **`AuditLog`** — action-level audit trail (userId, action, entityType, entityId, IP, userAgent).

After any `schema.prisma` change, always run `npm run db:generate` before running or building.

## Key Conventions

- **PII minimisation** is a hard requirement: never store raw mobile numbers or full Aadhaar. Use the existing hashing utilities in services.
- **Idempotency**: referral creation uses `clientGeneratedId` to safely replay offline-queued requests — preserve this pattern for any new offline-capable mutations.
- **Validation at the boundary**: add a Zod schema in `src/schemas/` and apply the `validate` middleware on the route — never validate inside controllers or services.
- **Tests are integration tests**: `src/tests/` uses `supertest` against the real Express app. Tests run sequentially (`--runInBand`) because they share DB state. Do not mock the database.
- **Read replica**: `DATABASE_READ_REPLICA_URL` is supported in Prisma config for read-heavy queries — use the read client from `src/lib/prisma.ts` for list/find operations.
