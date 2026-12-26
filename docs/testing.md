# Testing & Quality Assurance

RentTogether enforces automated verification across backend logic, security boundaries, concurrent reservation locking, and frontend components.

## 1. Backend Unit, API & Security Tests (Django TestCase)

```powershell
# Run the complete Django test suite across all apps
.venv\Scripts\python.exe backend/manage.py test apps
```

Coverage across modular apps:
- `apps.core.tests`: Image magic-byte/MIME validation, XSS URL rejection, unauthenticated PII hiding on `/profiles/verification-status/`, decimal query validation (`400` vs `500`), cross-college availability isolation, dispute state guards, read-only `avatar_url`.
- `apps.accounts.tests`: Domain whitelist enforcement, duplicate roll number rejection, OTP flow, admin verification workflow.
- `apps.availability.tests`: Half-open `[start, end)` boundary collisions, temporary hold expiration cleanup, owner block authorization.
- `apps.bookings.tests`: State machine transitions, dual cash confirmation, cryptographic OTP/QR pickup & return verification, hourly calculations, end-to-end rental lifecycle.
- `apps.listings.tests` & `apps.marketplace.tests`: Image upload validation, pricing engine schema/bounds, blocked-item filtering, wishlist & search ranking.
- `apps.profiles.tests`, `apps.recommendations.tests`, `apps.sustainability.tests`, `apps.administration.tests`, `apps.fraud_management.tests`, `apps.notifications.tests`.

## 2. Concurrency & Anti-Double-Booking Benchmark

`backend/tests/benchmark_concurrency.py` launches **50 barrier-synchronized worker threads** (`ThreadPoolExecutor` + `threading.Barrier`) issuing simultaneous `POST /api/v1/bookings/create/` requests against an isolated temporary SQLite database (WAL mode) for the exact same item and overlapping date range:

```powershell
.venv\Scripts\python.exe backend/tests/benchmark_concurrency.py
```

Expected invariants:
- `HTTP 201 Created`: strictly `1`
- `HTTP 409 Conflict`: strictly `49`
- `Booking` rows & `ItemAvailabilityBlock` rows created: strictly `1` (`0` double-bookings)

## 3. Frontend Component & Utility Tests (Vitest + React Testing Library)

```bash
npm --prefix frontend run test
```

Tests under `frontend/src/__tests__/` cover:
- `media.test.ts`: Cloudinary `f_auto,q_auto` injection, duplicate transform prevention, local `/media/` base resolution.
- `SustainabilityImpactWidget.test.tsx`: Skeleton state and database-backed contribution/savings rendering.
- `ItemCard.test.tsx`: Condition badges, availability tags, and click selection callbacks.

## 4. Static Analysis & Production Build Checks

```bash
# Python static checks
.venv\Scripts\python.exe -m ruff check backend

# Frontend linting, strict TypeScript type-checking & Vite bundle
npm --prefix frontend run lint
npm --prefix frontend exec tsc -- --noEmit
npm --prefix frontend run build
```
