# RentTogether — Intra-Campus Peer-to-Peer Resource Sharing Platform

<div align="center">

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![React](https://img.shields.io/badge/React-18.3-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC?logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.18-A30000?logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![PostgreSQL](https://img.shields.io/badge/Neon%20Postgres-18-00E599?logo=postgresql&logoColor=white)](https://neon.tech/)
[![Cloudinary](https://img.shields.io/badge/Cloudinary-CDN-3448C5?logo=cloudinary&logoColor=white)](https://cloudinary.com/)
[![Vercel](https://img.shields.io/badge/Vercel-Live%20App-black?logo=vercel&logoColor=white)](https://renttogether.vercel.app/)
[![Render](https://img.shields.io/badge/Render-Live%20API-46E3B7?logo=render&logoColor=black)](https://renttogether.onrender.com/api/v1/health/)

**Share Smart. Save More. Live Better.**  
*A concurrency-safe, peer-to-peer equipment sharing platform engineered exclusively for verified university campuses.*

🚀 **[Live Production App](https://renttogether.vercel.app/)** · 🩺 **[API Health Check](https://renttogether.onrender.com/api/v1/health/)** · 📚 **[Technical Docs](docs/architecture.md)** · 🐛 **[Report Issue](https://github.com/nittasamith1/RentTogether/issues)**

</div>

---

## 📌 Table of Contents

- [Project Overview](#-project-overview)
- [Problem Statement](#-problem-statement)
- [Why This Project Matters](#-why-this-project-matters)
- [Live Production Deployments](#-live-production-deployments)
- [Key Features & Main Functionalities](#-key-features--main-functionalities)
- [Performance & Concurrency Benchmarks](#-performance--concurrency-benchmarks)
- [Technology Stack](#-technology-stack)
- [System Architecture](#-system-architecture)
- [Application Workflow](#-application-workflow)
- [Database Schema Overview](#-database-schema-overview)
- [API Documentation & Examples](#-api-documentation--examples)
- [Project Folder Structure](#-project-folder-structure)
- [Installation, Environment & Running Locally](#-installation-environment--running-locally)
- [Demo Access](#-demo-access)
- [Running Tests & Quality Checks](#-running-tests--quality-checks)
- [Docker & Deployment](#-docker--deployment)
- [Technical Documentation Suite](#-technical-documentation-suite)
- [Known Limitations & Future Improvements](#-known-limitations--future-improvements)
- [Contribution Guidelines](#-contribution-guidelines)
- [License](#-license)

---

## 🎯 Project Overview

**RentTogether** is a full-stack, intra-campus resource sharing marketplace built with **React 18 + TypeScript + Vite** on the frontend and **Django + Django REST Framework + PostgreSQL** on the backend. Designed for closed university communities (**Aditya University** in Version 1), a single verified student account operates fluidly as both a **Lender (Owner)** and a **Borrower (Renter)** with dual-stage institutional identity verification, atomic double-booking prevention, cryptographic OTP/QR campus handovers, and database-driven sustainability impact analytics.

---

## 🧩 Problem Statement

University students routinely buy expensive academic gear—scientific calculators (e.g., Casio fx-991CW), engineering drafters, lab aprons, IoT microcontroller kits, and cameras—that are needed for only a few days or weeks per semester. Meanwhile, peers on the same campus already own these exact resources sitting idle in hostel rooms, yet informal sharing lacks availability scheduling, handover accountability, and fair pricing guidance.

---

## 🌍 Why This Project Matters

- **Financial Accessibility:** Eliminates retail purchase barriers and security deposits (`₹0.00` deposit, `0%` platform fee) by anchoring accountability to verified college student IDs.
- **Zero-Collision Engineering:** Guarantees booking integrity under concurrent load using transactional database row locking (`SELECT ... FOR UPDATE`) and half-open `[start, end)` availability blocks.
- **Measurable Sustainability Impact:** Tracks real money saved versus retail purchases and embodied e-waste avoided strictly from verified database records.

---

## 🌐 Live Production Deployments

| Component | Platform | URL / Endpoint |
|---|---|---|
| **Frontend Web App** | Vercel | [https://renttogether.vercel.app/](https://renttogether.vercel.app/) |
| **Backend REST API** | Render | [https://renttogether.onrender.com/](https://renttogether.onrender.com/) |
| **API Health & Readiness** | Render | [https://renttogether.onrender.com/api/v1/health/](https://renttogether.onrender.com/api/v1/health/) |
| **Database** | Neon Serverless | PostgreSQL 18 (`ap-southeast-1`, SSL) |
| **Media & Asset CDN** | Cloudinary | WebP transformations & CDN delivery |

*(Live interactive screens can be explored directly via the deployed Vercel application and the One-Click Demo Student login.)*

---

## ✨ Key Features & Main Functionalities

- **Two-Stage Institutional Authentication:** Restricts signup to whitelisted university domains, verifies email via 6-digit hashed OTP (`5m` TTL), validates student ID uploads (size, extension, MIME, Pillow verification), and gates marketplace access until Campus Admin approval.
- **Real-Time Availability Calendar & Anti-Collision Engine:** Uses half-open `[start_datetime, end_datetime)` intervals with `BookingService` row locking (`select_for_update`) and database `CheckConstraint` guards.
- **In-Person Zero-Deposit Settlement & Handover Pass:** Peer-to-peer cash confirmation with single-use 6-digit OTPs and HMAC-SHA256 QR tokens (`HandoverService`), plus condition evidence uploads.
- **Marketplace Search, Filters & Wishlist:** Multi-criteria filtering (keyword, category, price range, condition, availability window, pickup spot, minimum owner rating), sorting, pagination, and optimistic wishlist toggles.
- **Heuristic Fair Pricing, Fraud Guardrails & Department Picks:** Lightweight `0 MB`-overhead pricing engine (`ml_engine/services/pricing_service.py`), perceptual `dHash` duplicate/price-gouging risk quarantine (`fraud_management/`), and department-aware recommendations (`recommendations/`).
- **Database-Accurate Sustainability Analytics:** Computes personal savings (`max(0, retail_price - rental_fee)`), embodied e-waste reduction, CO₂ equivalent, and dynamic campus contribution percentiles strictly from verified borrower bookings (`impact_calculator.py`).
- **Campus Admin Portal:** Student ID approval/rejection queue, dispute arbitration workflow, and live platform health metrics.

---

## ⚡ Performance & Concurrency Benchmarks

### 1. Anti-Double-Booking Load Test (`backend/tests/benchmark_concurrency.py`)
Simulates **50 barrier-synchronized threads** (`ThreadPoolExecutor` + `threading.Barrier`) sending simultaneous `POST /api/v1/bookings/create/` requests for the exact same item and overlapping rental interval against an isolated database:

| Metric | Measured Result |
|---|---|
| **Concurrent Booking Threads** | `50` simultaneous requests |
| **Confirmed (`HTTP 201 Created`)** | **`1`** |
| **Rejected (`HTTP 409 Conflict`)** | **`49`** (`AVAILABILITY_CONFLICT`) |
| **Double-Bookings / Unexpected Errors** | **`0`** (`Booking` = `1`, `ItemAvailabilityBlock` = `1`) |
| **Total Wall-Clock Execution Time** | `4,072.89 ms` |
| **Median (`p50`) / `p95` Latency** | `2,961.64 ms` / `3,854.11 ms` |

### 2. Query & Frontend Architecture Optimizations
- **Composite Indexing & Prefetching:** Composite DB indexes on `(owner, status)`, `(renter, status)`, `(item, start_datetime, end_datetime)`, and `(status, is_published)`, plus `select_related` / `prefetch_related` across bookings, listings, reviews, and marketplace queries.
- **Zero-Layout-Shift SPA Shell:** `AppLayout` keeps `<Sidebar>`, `<Navbar>`, and `<TopProgressBar>` mounted while rendering lazy routes inside `<Suspense fallback={<PageContentSkeleton />}>` with `requestIdleCallback` prefetching and TanStack Query `30s` cache windows.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18.3, TypeScript 5.6, Vite 5.4, Tailwind CSS 3.4, TanStack Query v5, React Router DOM v6, Axios, Framer Motion, Lucide Icons |
| **Backend** | Python 3.12+, Django 5.2, Django REST Framework 3.18, SimpleJWT, django-cors-headers |
| **Database** | Neon Serverless PostgreSQL 18 (`psycopg` v3, `dj-database-url`), SQLite (local/test fallback) |
| **Media & Storage** | Cloudinary Python SDK & CDN, Pillow image header verification |
| **Tooling & CI/CD** | Ruff, ESLint, Prettier, Vitest, React Testing Library, Docker, Gunicorn, WhiteNoise, GitHub Actions |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    User["Student / Admin Browser"] -->|HTTPS + JWT| Vercel["Vercel Edge CDN (React 18 + Vite)"]
    Vercel -->|REST API JSON| Render["Render Gunicorn Service (Django 5 + DRF)"]

    subgraph Backend ["Django Modular Monolith"]
        Auth["accounts & profiles (OTP, JWT, ID Verification)"]
        Market["marketplace & listings (Discovery, Pricing, Fraud)"]
        Booking["bookings & availability (FSM, Row Locks, QR/OTP)"]
        Analytics["sustainability & administration"]
    end

    Render --> Backend
    Backend -->|ACID + SELECT FOR UPDATE| Neon["Neon PostgreSQL 18"]
    Market -->|WebP Uploads| Cloudinary["Cloudinary CDN"]
```

For request lifecycles and component tradeoffs, see [docs/architecture.md](docs/architecture.md).

---

## 🔄 Application Workflow

1. **Register & Verify:** Student registers with university email + student ID card -> verifies 6-digit email OTP -> approved by Campus Admin.
2. **Discover or List:** Owner lists gear (protected by pricing guidance & risk check) or Renter filters intra-campus listings.
3. **Reserve Atomically:** Renter requests `[start, end)` dates -> `BookingService` locks item row and places availability hold (`PENDING_APPROVAL`).
4. **Approve & Settle Offline Cash:** Owner accepts -> both parties confirm zero-deposit cash exchange (`PAID_CONFIRMED`).
5. **Cryptographic Handover & Return:** Pickup & return verified via single-use 6-digit OTP or QR token -> Owner completes inspection -> `COMPLETED` + mutual reviews + live sustainability update.

---

## 🗄️ Database Schema Overview

Core relational tables are tenant-scoped via `College`:
- **Identity:** `College`, `User` (custom email-based auth), `EmailOTP`, `StudentProfile`, `StudentVerification`, `StudentReview`
- **Catalog & Scheduling:** `Category`, `Item`, `ItemImage`, `Wishlist`, `ItemAvailabilityBlock` (enforces `CheckConstraint(start_date < end_date)` and half-open `[start, end)` intervals)
- **Transactions & Moderation:** `Booking`, `BookingStatusHistory`, `HandoverVerification`, `HandoverVerificationEvent`, `HandoverEvidence`, `FraudAlert`, `Dispute`, `Notification`

See full ER diagram and index tables in [docs/database-design.md](docs/database-design.md).

---

## 📡 API Documentation & Examples

Full endpoint reference is documented in [docs/api-documentation.md](docs/api-documentation.md).

**Example — Atomic Booking Creation (`POST /api/v1/bookings/create/`):**

```bash
curl -X POST https://renttogether.onrender.com/api/v1/bookings/create/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "item_id": "550e8400-e29b-41d4-a716-446655440000",
    "start_date": "2026-12-28",
    "end_date": "2026-12-30",
    "pickup_spot": "Central Library Entrance"
  }'
```

- **Success (`201 Created`):** Returns booking UUID, `booking_code`, server-computed `hourly_rate`, `total_rental_fee`, `security_deposit: "0.00"`, and `allowed_actions`.
- **Conflict (`409 Conflict`):** Returns `{"detail": "Item is already unavailable for requested interval...", "error": "AVAILABILITY_CONFLICT"}`.

---

## 📁 Project Folder Structure

```text
RentTogether/
├── .github/workflows/ci.yml       # Automated Ruff, Django tests, benchmark, ESLint, Vitest, Vite build
├── backend/
│   ├── apps/
│   │   ├── accounts/              # Auth, JWT, OTP, college domains, seed commands
│   │   ├── administration/        # Admin verification queue, disputes, platform analytics
│   │   ├── availability/          # Half-open availability blocks & collision engine
│   │   ├── bookings/              # Booking FSM, concurrency locking, QR/OTP handover
│   │   ├── core/                  # Shared media URL helpers, image upload & URL validators, security tests
│   │   ├── fraud_management/      # Deterministic anomaly scoring & perceptual dHash guardrails
│   │   ├── listings/              # Item CRUD, Cloudinary uploads, rental history
│   │   ├── marketplace/           # Search, filtering, popularity & wishlist
│   │   ├── notifications/         # In-app notifications & history cleanup
│   │   ├── profiles/              # Profiles, ID resubmission, reputation & reviews
│   │   ├── recommendations/       # Department & complementary gear picks
│   │   └── sustainability/        # DB-backed savings, e-waste & campus contribution analytics
│   ├── config/                    # Settings, URLs, WSGI/ASGI, exception handler, health probes
│   ├── ml_engine/                 # Heuristic fair-pricing service, dataset generator & artifacts
│   ├── tests/benchmark_concurrency.py
│   ├── Dockerfile
│   ├── gunicorn.conf.py
│   ├── manage.py
│   ├── requirements.txt           # Production runtime deps (<300 MB RAM)
│   └── requirements-dev.txt       # Development & Ruff linting deps
├── frontend/
│   ├── src/
│   │   ├── __tests__/             # Vitest + React Testing Library component & util tests
│   │   ├── assets/                # Brand icon asset
│   │   ├── components/            # availability, bookings, common, layout, listings, marketplace, sustainability
│   │   ├── context/               # AuthContext, DialogContext
│   │   ├── hooks/                 # TanStack Query hooks
│   │   ├── pages/                 # Dashboard, Marketplace, Rentals, Bookings, Analytics, Profile, Settings, Admin, Auth
│   │   ├── services/              # Axios API client & endpoint wrappers
│   │   ├── types/                 # Shared TypeScript interfaces
│   │   └── utils/                 # Media URL helpers
│   ├── Dockerfile
│   ├── eslint.config.js
│   ├── nginx.conf
│   ├── package.json
│   └── vitest.config.ts
├── docs/                          # Modular engineering & architecture docs
├── .editorconfig
├── .env.example
├── CONTRIBUTING.md
├── docker-compose.yml
├── LICENSE
├── Makefile
├── pyproject.toml
├── render.yaml
└── vercel.json
```

---

## 💻 Installation, Environment & Running Locally

### 1. Environment Variable Configuration
Copy `.env.example` to `backend/.env` (never commit `.env` files):

```ini
SECRET_KEY=replace-with-cryptographically-random-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=                      # Optional Neon Postgres URL; blank uses local SQLite
CLOUDINARY_CLOUD_NAME=             # Optional for remote media CDN
CLOUDINARY_API_KEY=
CLOUDINARY_API_SECRET=
```

Create `frontend/.env.development`:

```ini
VITE_API_URL=http://localhost:8000
```

### 2. Run Backend & Frontend Locally

```powershell
# Backend
python -m venv .venv
.venv\Scripts\activate
pip install -r backend/requirements-dev.txt
python backend/manage.py migrate
python backend/manage.py seed_phase01
python backend/manage.py runserver

# Frontend (separate terminal)
npm --prefix frontend install
npm --prefix frontend run dev
```

*Frontend:* `http://localhost:5173/` · *Backend API:* `http://localhost:8000/` · *Health:* `http://localhost:8000/api/v1/health/`

---

## 🔑 Demo Access

> **Security Notice:** Real institutional credentials, personal accounts, and production secrets are excluded from this repository.

Local seed commands (`seed_phase01`, `seed_marketplace_items`) read optional environment variables (`SEED_STUDENT_PASSWORD`, `SEED_ADMIN_PASSWORD`, `SEED_TEST_PASSWORD`, `SEED_OWNER_EMAIL`) with generic development placeholders:

| Role | Placeholder Fixture Email | Local Dev Env Variable | Access Scope |
|---|---|---|---|
| **Demo Student** | `demo_student@adityauniversity.in` | `SEED_STUDENT_PASSWORD` | Marketplace, Listings, Bookings, Sustainability |
| **Test Owner Fixture** | `testuser@adityauniversity.in` | `SEED_TEST_PASSWORD` | Listing owner fixture |
| **Campus Admin** | `admin@adityauniversity.in` | `SEED_ADMIN_PASSWORD` | ID Verification Queue & Dispute Mediation |
| **Live Public Sandbox** | One-Click **Demo Student** button on [Login Page](https://renttogether.vercel.app/login) | Managed via UI | Instant exploration on production Vercel app |

---

## 🧪 Running Tests & Quality Checks

```powershell
# Backend unit, integration & security tests
.venv\Scripts\python.exe backend/manage.py test apps

# 50-thread anti-double-booking concurrency benchmark
.venv\Scripts\python.exe backend/tests/benchmark_concurrency.py

# Backend Ruff static analysis
.venv\Scripts\python.exe -m ruff check backend

# Frontend Vitest suite, ESLint, strict TypeScript & production build
npm --prefix frontend run test
npm --prefix frontend run lint
npm --prefix frontend exec tsc -- --noEmit
npm --prefix frontend run build
```

*(Shortcut commands are also provided in [Makefile](Makefile).)*

---

## 🐳 Docker & Deployment

Run both production-like containers locally with Docker Compose:

```bash
docker compose up --build
```

For Vercel, Render, Neon PostgreSQL, and Cloudinary setup details, see [docs/deployment.md](docs/deployment.md).

---

## 📚 Technical Documentation Suite

- [docs/architecture.md](docs/architecture.md) — System architecture, booking FSM, request lifecycle, tradeoffs
- [docs/database-design.md](docs/database-design.md) — ER diagram, constraints, half-open intervals, indexes
- [docs/api-documentation.md](docs/api-documentation.md) — REST endpoints, payloads, error envelope
- [docs/authentication.md](docs/authentication.md) — Two-stage verification, JWT rotation, throttling, PII rules
- [docs/security.md](docs/security.md) — Defense-in-depth controls & upload validation
- [docs/testing.md](docs/testing.md) — Test matrix, concurrency benchmark, Vitest suite
- [docs/development-guide.md](docs/development-guide.md) — Local environment, conventions, Makefile
- [docs/deployment.md](docs/deployment.md) — Cloud stack, Gunicorn tuning, Docker Compose
- [docs/scope.md](docs/scope.md) — Version 1 single-campus functional scope

---

## 🔭 Known Limitations & Future Improvements

### Known Limitations
- **Single-College Scope (V1):** Registration, discovery, and verification are scoped to one active institution (`College` tenant filter), though schema foreign keys are multi-tenant ready.
- **No Active Celery/Redis Worker in Slim Production Runtime:** Auto-cancellation/overdue notification sweep functions exist in `apps/bookings/tasks.py` and history cleanup runs via `manage.py cleanup_expired_history`, but `requirements.txt` omits Celery/Redis to keep Render container RAM under 300 MB.
- **Browser-Local Settings Preferences:** Notification channel toggles and optional UPI peer handles on `SettingsPage` persist locally in `localStorage` rather than a dedicated backend preferences table.
- **Heuristic Pricing & Risk Engines:** Runtime pricing and fraud detection use deterministic formulas + perceptual hashing rather than live Scikit-learn/XGBoost inference for low-memory deployment efficiency.

### Future Improvements
- Multi-campus federation with university directory switching (V2).
- Scheduled serverless cron webhook or lightweight worker for automated overdue/expiration sweeps.
- Real-time WebSocket chat & instant push alerts for campus meetup coordination.

---

## 🤝 Contribution Guidelines

Contributions are welcome! Please review [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

---

## 📄 License

Licensed under the **MIT License** — see [LICENSE](LICENSE) for full terms.
