# RentTogether — Campus Resource Sharing Platform

<div align="center">

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![React](https://img.shields.io/badge/React-18.3-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC?logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![Django](https://img.shields.io/badge/Django-5.1-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.15-A30000?logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![PostgreSQL](https://img.shields.io/badge/Neon%20Postgres-18-00E599?logo=postgresql&logoColor=white)](https://neon.tech/)
[![Cloudinary](https://img.shields.io/badge/Cloudinary-CDN-3448C5?logo=cloudinary&logoColor=white)](https://cloudinary.com/)
[![Vercel](https://img.shields.io/badge/Vercel-Live%20App-black?logo=vercel&logoColor=white)](https://renttogether.vercel.app/)
[![Render](https://img.shields.io/badge/Render-Live%20API-46E3B7?logo=render&logoColor=black)](https://renttogether.onrender.com/api/v1/health/)

**Share Smart. Save More. Live Better.**  
*An AI-powered, concurrency-safe peer-to-peer sharing economy and equipment rental platform engineered for verified college campuses.*

🚀 **[Live Production App](https://renttogether.vercel.app/)** · 🩺 **[API Health Check](https://renttogether.onrender.com/api/v1/health/)** · 🐛 **[Report Issue](https://github.com/nittasamith1/RentTogether/issues)**

</div>

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Live Production Deployments](#-live-production-deployments)
- [Performance & Concurrency Benchmarks](#-performance--concurrency-benchmarks)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Project Structure](#-project-structure)
- [Technology Stack & Languages](#-technology-stack--languages)
- [Local Development Setup](#-local-development-setup)
- [Demo Access](#-demo-access)
- [Key Application Routes](#-key-application-routes)
- [Automated Testing Suite](#-automated-testing-suite)
- [Security & Performance Engineering](#-security--performance-engineering)
- [License](#-license)
- [Author & Acknowledgments](#-author--acknowledgments)

---

## 🎯 Overview

College students regularly spend substantial amounts of money purchasing items needed only temporarily—such as semester-specific textbooks, scientific calculators (e.g., Casio fx-991CW), drafters, lab aprons, DSLR cameras, electronics testing kits, and project hardware. Concurrently, seniors and fellow peers have these exact items sitting idle in their hostel rooms.

**RentTogether** bridges this divide by providing a high-trust, intra-campus rental exchange. Designed strictly for closed institutional communities (**Aditya University** in Version 1), RentTogether enables students to monetize underutilized gear while offering peers affordable access without security deposits or platform commissions.

### Version 1 Scope: Single-Campus High-Trust Network
- **Institutional Access:** Strict boundary access limited exclusively to verified campus students.
- **Campus Email Enforced:** Registration restricted to institution-authorized domains (`@adityauniversity.in`, `@aditya.ac.in`).
- **Contextual Dual-Role Identity:** A single student account acts fluidly as an **Owner** (lending gear) and a **Renter** (borrowing gear) with unified dashboards.
- **Dual-Stage Identity Verification:** 6-digit email OTP followed by student ID card upload (Cloudinary CDN) and Campus Administrator approval.
- **Physical Campus Meetup Hubs:** In-person handovers scheduled at verified campus landmarks (Central Library, Canteen, Gate 1).
- **In-Person Offline Cash (Zero-Deposit):** Direct peer-to-peer cash settlements with ₹0 platform fees and ₹0 security deposit.
- **Dynamic Database-Driven Impact:** Sustainability metrics and personal financial savings calculated strictly from verified database records with zero synthetic fallbacks.

---

## 🌐 Live Production Deployments

| Component | Platform | URL / Endpoint | Status |
|---|---|---|---|
| **Frontend Web App** | Vercel | [https://renttogether.vercel.app/](https://renttogether.vercel.app/) | ![Active](https://img.shields.io/badge/Status-Live-brightgreen) |
| **Backend REST API** | Render | [https://renttogether.onrender.com/](https://renttogether.onrender.com/) | ![Active](https://img.shields.io/badge/Status-Live-brightgreen) |
| **API Health Check** | Render | [https://renttogether.onrender.com/api/v1/health/](https://renttogether.onrender.com/api/v1/health/) | ![Healthy](https://img.shields.io/badge/Health-200%20OK-brightgreen) |
| **Database** | Neon Serverless | `PostgreSQL 18 (ap-southeast-1)` | ![Encrypted](https://img.shields.io/badge/Postgres-Neon%20SSL-blue) |
| **Media & Asset CDN** | Cloudinary | Global Multi-Region CDN | ![Optimized](https://img.shields.io/badge/CDN-Cloudinary-blueviolet) |

---

## ⚡ Performance & Concurrency Benchmarks

### 1. Anti-Race-Condition Load Test (`50 Concurrent Threads -> 0 Double-Bookings`)
To prove resilience against concurrent reservation spikes, `backend/tests/benchmark_concurrency.py` launches **50 synchronized threads** (`ThreadPoolExecutor` + `threading.Barrier`) issuing simultaneous `POST /api/v1/bookings/create/` requests for the exact same item and overlapping date interval.

- **Locking Mechanism:** PostgreSQL row-level pessimistic locking (`Item.objects.select_for_update(of=('self',))`) inside `@transaction.atomic` (with a re-entrant per-item concurrency mutex on SQLite for local test parity) serializes colliding requests and checks half-open `[start_datetime, end_datetime)` blocks via `AvailabilityService`.
- **Verified Benchmark Results:**

| Metric | Measured Result |
|---|---|
| **Concurrent Booking Threads** | `50` simultaneous requests (barrier-synchronized) |
| **Bookings Confirmed (`HTTP 201 Created`)** | **`1`** |
| **Conflicts Rejected (`HTTP 409 Conflict`)** | **`49`** (`AVAILABILITY_CONFLICT`) |
| **Double-Bookings / Unexpected Errors** | **`0`** (`Booking` rows = `1`, `ItemAvailabilityBlock` rows = `1`) |
| **Total Wall-Clock Execution Time** | `4,072.89 ms` |
| **Median (`p50`) / `p95` Latency** | `2,961.64 ms` / `3,854.11 ms` |

Reproduce locally:
```powershell
.venv\Scripts\python.exe backend/tests/benchmark_concurrency.py
```

### 2. Database Indexing & Query Optimizations
- **Composite Booking Indexes (`bookings_booking`):** Indexed on `(owner, status)`, `(renter, status)`, `(item, status)`, `(start_date, end_date)`, and `(start_datetime, end_datetime)` for O(log N) renter/owner filtering and overlap scans.
- **Availability Interval Indexes (`availability_itemavailabilityblock`):** Composite indexes on `(item, start_date, end_date)`, `(item, start_datetime, end_datetime)`, and `(reason, expires_at)` paired with a database-level `CheckConstraint(start_date < end_date)`.
- **Marketplace Discovery Indexes (`listings_item`):** Composite indexes on `(status, is_published)`, `(category, rental_price_per_day)`, and `(owner, status)`, paired with `select_related` / `prefetch_related` to eliminate N+1 queries.
- **Serverless Connection & Memory Caching:** Configured Neon `conn_max_age=600`, `CONN_HEALTH_CHECKS=True`, `DISABLE_SERVER_SIDE_CURSORS=True`, and Django `LocMemCache` (`180s` TTL) to minimize round-trip latency.

### 3. Zero-Layout-Shift Frontend Architecture
- **Persistent Shell Layout:** `AppLayout` keeps `<Sidebar>`, `<Navbar>`, and `<TopProgressBar>` permanently mounted while wrapping only `<Outlet />` inside `<Suspense fallback={<PageContentSkeleton />}>`, preventing full-page HTML flashes during route navigation.
- **Eager Core + Idle Prefetching:** `DashboardPage`, `MarketplacePage`, and `LoginPage` load eagerly at initial paint while secondary routes are dynamically code-split and prefetched via `requestIdleCallback`.
- **TanStack Query Caching:** `30s` `staleTime` and `10m` `gcTime` with `refetchOnWindowFocus: false` deliver instant repeat tab transitions without redundant API storms.

---

## ✨ Key Features

### 🎓 1. Institutional Identity & Verification Guardrails
- **Domain-Restricted Authentication:** Only institutional email addresses are permitted to create accounts.
- **Two-Tier Verification:** Email verification via time-limited 6-digit OTP combined with student physical ID card upload and administrator review.
- **Trust Badges:** Verified students display institutional verification badges across all listings and public profiles.

### 📅 2. Real-Time Availability Calendar & Anti-Collision Engine
- **Visual Month/Week Calendar:** Color-coded availability calendar displaying booked dates, pending approvals, and instant open slots.
- **Zero Double-Bookings:** Half-open interval `[start_datetime, end_datetime)` collision detection backed by transactional row-level locking.
- **Dynamic Date Filtering:** Past dates and conflicting date ranges are automatically disabled in real time.

### 💵 3. In-Person Offline Cash & Zero-Deposit Model
- **No Escrow or Processing Fees:** Pure peer-to-peer cash exchange upon physical item receipt.
- **Zero Security Deposit (₹0.00):** Trust is anchored to verified student identity cards rather than financial collateral.
- **Clear Financial Breakdowns:** Transparent rental rate summaries (`₹/day` and `₹/hour`) with server-authoritative decimal arithmetic.

### 🔐 4. Cryptographic Handover & Return Verification
- **Dual OTP / QR Code Protocol:** Handover and return transitions require cross-verification using single-use 6-digit passcodes or scannable QR tokens.
- **Photo Evidence Capture:** Students upload timestamped condition photos during pickup and return to ensure dispute-free handovers.

### 📊 5. Verified Database Sustainability & Savings Analytics
- **Personal Savings Calculation:** Accurately computes money saved vs. retail purchase strictly for items the student borrowed as a renter:
  $$\text{Money Saved} = \text{Item Retail Price} - \text{Total Rental Fee Paid}$$
- **Embodied Waste Avoidance:** Tracks electronic and academic waste avoided (kg) using category-specific lifecycle benchmarks.
- **Dynamic Campus Contribution:** Visual donut gauge calculating the student's exact share against all completed rentals in their university network:
  $$\text{Campus Contribution} = \left(\frac{\text{Student Completed Rentals}}{\text{Campus Total Completed Rentals}}\right) \times 100$$
- **Zero Synthetic Fallbacks:** All metrics are derived directly from verified relational database rows, preventing cross-user data mixing or mock fallback defaults.

### 🤖 6. AI Academic Calendar Recommendations & Fair Pricing
- **Department-Aware Suggestions:** Recommends equipment tailored to the student's specific engineering department (CSE, AIML, ECE, Mechanical, Civil) and semester academic milestone.
- **Contextual Curriculum Badges:** Dynamic tags such as *“AIML Core Math & Exam Gear”*, *“IoT & Embedded Systems Lab”*, and *“Engineering Graphics Essential”*.
- **Anomaly & Price Guardrails:** Automated listing inspection and fair rental pricing estimates calibrated to campus item categories.

### 🔔 7. Notifications & Storage Management
- **Instant System Alerts:** Timely in-app updates for booking requests, approvals, cancellations, and return deadlines.
- **Database Storage Cleanup:** Integrated action to clear read notifications and cancelled history logs.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    User["Student Browser / Mobile Device"] -->|HTTPS / REST API| Vercel["Vercel Edge CDN (React 18 + Vite)"]
    Vercel -->|JSON / JWT / CORS| Render["Render Web Service (Django 5 + Gunicorn)"]

    subgraph Backend ["Django Modular Monolith Services"]
        Render --> Auth["SimpleJWT & Institutional OTP Auth"]
        Render --> Booking["Booking FSM & Availability Service"]
        Render --> Recs["Department Recommendation Engine"]
        Render --> Impact["Sustainability Impact Calculator"]
        Render --> Handover["QR / OTP Handover Service"]
    end

    Booking -->|SELECT FOR UPDATE / SSL| Neon["Neon Serverless PostgreSQL (v18)"]
    Auth -->|SQL / SSL| Neon
    Impact -->|Aggregations| Neon
    Render -->|Authenticated Upload & WebP CDN| Cloudinary["Cloudinary Media CDN"]
```

---

## 📁 Project Structure

```text
RentTogether/
├── .github/                       # CI/CD Workflows & GitHub issue templates
├── backend/                       # Django 5 REST Framework Backend
│   ├── apps/
│   │   ├── accounts/              # Custom User, Institutional Verification, College Tenant
│   │   ├── administration/        # Admin Portal, Verifications, Disputes, Platform Analytics
│   │   ├── availability/          # Availability Rules, Blocks & Half-Open Slot Locks
│   │   ├── bookings/              # State Machine, Concurrency Locking, Handover & Returns
│   │   ├── fraud_management/      # Listing Anomaly & Fraud Isolation Engine
│   │   ├── listings/              # Item Listings, Categories, Image Uploads, AI Pricing
│   │   ├── marketplace/           # Public Marketplace, Search & Advanced Filtering
│   │   ├── notifications/         # In-App Notification System & History Cleanup
│   │   ├── profiles/              # Student Profiles & Identity Verifications
│   │   ├── recommendations/       # Personalized Department Picks & Popular Campus Gear
│   │   ├── reviews/               # Bidirectional Ratings & Written Feedback
│   │   └── sustainability/        # Campus & Student Carbon / Waste / Financial Savings Engine
│   ├── config/                    # Django Settings, URLs, WSGI/ASGI, Health Check
│   ├── ml_engine/                 # Trained Machine Learning Artifacts & Training Datasets
│   ├── tests/
│   │   └── benchmark_concurrency.py # 50-thread anti-double-booking load benchmark
│   ├── Dockerfile                 # Multi-stage production container
│   ├── manage.py                  # Django CLI management entry point
│   └── requirements.txt           # Python dependencies (Django, DRF, Cloudinary, psycopg)
├── frontend/                      # React 18 + TypeScript + Vite SPA
│   ├── src/
│   │   ├── components/            # Reusable UI Components
│   │   │   ├── bookings/          # Availability Calendar, Handover Modal, QR Scanner / OTP
│   │   │   ├── common/            # TopProgressBar, Skeleton loaders, Dialogs, Logo
│   │   │   ├── layout/            # AppLayout, Navbar, Sidebar (persistent zero-flash shell)
│   │   │   ├── listings/          # CreateListingWizard, ListingCard, RentalHistoryModal
│   │   │   ├── marketplace/       # ItemCard, ItemDetailModal, PopularResources, Filters
│   │   │   ├── sustainability/    # SustainabilityImpactWidget, Eco Badges
│   │   │   └── reviews/           # LeaveReviewModal, StarRating, ReviewList
│   │   ├── context/               # AuthContext, DialogContext
│   │   ├── hooks/                 # Custom React hooks (useBookings, useListings, useMyImpact)
│   │   ├── pages/                 # Full Page Views (Dashboard, Marketplace, Rentals, Admin)
│   │   │   ├── admin/             # AdminDashboardPage, AdminVerificationsPage
│   │   │   └── auth/              # LoginPage, RegisterPage, VerificationPendingPage
│   │   ├── services/              # Axios HTTP client, API service endpoints
│   │   ├── types/                 # TypeScript interfaces and schema types
│   │   └── utils/                 # Media URL helpers, date formatting, analytics helpers
│   ├── index.html                 # Single Page Application HTML root
│   ├── package.json               # Node.js dependencies and scripts
│   ├── tailwind.config.js         # Custom Tailwind theme and design tokens
│   ├── tsconfig.json              # TypeScript compilation rules
│   └── vite.config.ts             # Vite build and proxy configuration
├── docs/                          # Architecture & Scope specifications
│   ├── ARCHITECTURE.md            # Detailed system architecture document
│   └── SCOPE.md                   # Version 1 Scope & Boundary specification
├── docker-compose.yml             # Full-stack local Docker container orchestrator
├── render.yaml                    # Render Cloud deployment blueprint
├── vercel.json                    # Vercel SPA routing and header configuration
├── LICENSE                        # MIT License
└── README.md                      # Comprehensive project documentation
```

---

## 🛠️ Technology Stack & Languages

| Layer | Technologies & Languages |
|---|---|
| **Languages** | TypeScript 5.6, Python 3.12+, SQL (PostgreSQL), HTML5 / CSS3 |
| **Frontend UI / SPA** | React 18.3, Vite 5.4, Tailwind CSS 3.4, Framer Motion 14, Lucide Icons |
| **State & Data Fetching** | TanStack Query v5, React Router DOM v6, React Hook Form, Zod, Axios |
| **Backend Framework** | Django 5.1, Django REST Framework 3.15, SimpleJWT (HMAC-SHA256) |
| **AI / Machine Learning** | Scikit-Learn, Joblib, Pandas, NumPy (`ml_engine/`) |
| **Database & Concurrency** | Neon Serverless PostgreSQL 18 (`psycopg` v3), `SELECT ... FOR UPDATE` Row Locking |
| **Image & Media Storage** | Cloudinary Python SDK & CDN (automatic WebP compression & aspect transforms) |
| **Production & Hosting** | Gunicorn, WhiteNoise, Docker, Vercel (Edge SPA), Render (API Web Service) |

---

## 💻 Local Development Setup

### Prerequisites
- **Python:** `3.12` or higher
- **Node.js:** `20.x` or higher (`npm 10+`)
- **Git**

### 1. Backend Setup (Django API)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/nittasamith1/RentTogether.git
   cd RentTogether
   ```

2. **Create and activate a virtual environment:**
   ```powershell
   # Windows PowerShell:
   python -m venv .venv
   .venv\Scripts\activate

   # macOS / Linux:
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install Python dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**  
   Copy `.env.example` to `backend/.env` and populate your own secrets (never commit `.env` files):
   ```ini
   SECRET_KEY=django-insecure-local-dev-key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   # Optional: Connect to Neon PostgreSQL instead of local SQLite
   # DATABASE_URL=postgresql://user:password@host/dbname?sslmode=require
   # Optional: Cloudinary credentials
   # CLOUDINARY_CLOUD_NAME=your_cloud_name
   # CLOUDINARY_API_KEY=your_api_key
   # CLOUDINARY_API_SECRET=your_api_secret
   ```

5. **Run database migrations & initialize campus seed fixtures:**
   ```bash
   python manage.py migrate
   python manage.py seed_phase01
   ```

6. **Start the development server:**
   ```bash
   python manage.py runserver
   ```
   *API Root:* `http://localhost:8000/` · *Health Check:* `http://localhost:8000/api/v1/health/`

### 2. Frontend Setup (React + Vite)

```bash
cd frontend
npm install
# Create frontend/.env.development with: VITE_API_URL=http://localhost:8000
npm run dev
```
*Client SPA:* `http://localhost:5173/`

### 3. Single-Command Docker Deployment

```bash
docker compose up --build
```

---

## 🔑 Demo Access

> **Security Notice:** Real institutional student credentials, production passwords, and private API secrets are intentionally excluded from this repository.

When running locally with `python manage.py seed_phase01`, generic placeholder fixtures can be configured via environment variables (`SEED_STUDENT_PASSWORD`, `SEED_ADMIN_PASSWORD`, `SEED_OWNER_EMAIL`):

| Role | Placeholder Fixture Email | Local Dev Password | Access Scope |
|---|---|---|---|
| **Demo Student** | `demo_student@adityauniversity.in` | `DemoStudent@123` *(or `SEED_STUDENT_PASSWORD`)* | Student Marketplace, Listings, Bookings, Sustainability KPIs |
| **Test Owner Fixture** | `testuser@adityauniversity.in` | `TestPassword123!` *(or `SEED_TEST_PASSWORD`)* | Listing owner test fixture for local development |
| **Live Public Demo** | One-Click **Demo Student** button on [Login Page](https://renttogether.vercel.app/login) | Managed via UI | Instant sandbox exploration on deployed Vercel app |

---

## 🗺️ Key Application Routes

| Path | Purpose |
|---|---|
| `/` | **Student Dashboard:** Campus overview, active rental status, dynamic DB-backed KPI cards |
| `/marketplace` | **Marketplace / Explore:** Search with query debounce, department filters, hourly/daily pricing, availability |
| `/listings` | **My Inventory:** Campus gear management, toggle active availability, edit pricing, inspect rental history |
| `/listings/create` | **5-Step Resource Listing Wizard:** Condition assessment, Cloudinary image upload, verified campus handover |
| `/rentals` | **Rental Timeline & Handovers:** QR code display, 6-digit OTP verification, inspection checklist, return flows |
| `/bookings` | **Booking Calendar:** Interactive booking schedule and conflict-free reservation management |
| `/ai-insights` | **Campus Intelligence:** AI demand trends, optimal listing categories, predicted rental yields |
| `/sustainability`| **Sustainability Engine:** Embodied electronic waste avoided, carbon offset metrics, tree equivalents |
| `/profile` | **Student Profile:** Department, semester, campus trust score, institutional badge, peer reviews |
| `/admin` | **Admin Dashboard:** Campus platform metrics, dispute arbitration, student verification queue |
| `/admin/verifications`| **Admin Verification Portal:** Student ID review, one-click approvals and rejections |

---

## 🧪 Automated Testing Suite

```powershell
# Run All Backend Unit & Integration Tests
.venv\Scripts\python.exe backend/manage.py test

# Run 50-Thread Concurrency & Anti-Double-Booking Proof Benchmark
.venv\Scripts\python.exe backend/tests/benchmark_concurrency.py

# Run Full Frontend TypeScript Compilation & Production Vite Build
npm --prefix frontend run build
```

---

## 🔒 Security & Performance Engineering

- **Anti-Race Condition Concurrency:** Critical booking creation paths lock the target resource via `select_for_update(of=('self',))` inside atomic transactions, guaranteeing 0 double-bookings under simultaneous load.
- **Credential & Secret Hygiene:** `.env` files, database credentials, and Cloudinary API keys are strictly isolated outside version control via `.gitignore`.
- **Zero-Layout-Shift Navigation:** Persistent `AppLayout` shell, route prefetching, and TanStack Query caching eliminate full-page flashes.
- **Zero-Deposit Trust Framework:** Financial barriers are removed by anchoring student accountability to verified institutional student ID cards.
- **Cross-Site Security:** Strict CORS whitelist matching, CSRF protection, security headers (HSTS, `X-Frame-Options: DENY`), and SimpleJWT refresh token rotation.
- **Cloudinary Media Pipeline:** Direct authenticated uploads with automated WebP format compression, aspect transformations, and responsive CDN delivery.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author & Acknowledgments

**Samith Nitta**  
- **GitHub:** [@nittasamith1](https://github.com/nittasamith1)

*Engineered for university students to share smart, save money, and build a more sustainable campus.*
