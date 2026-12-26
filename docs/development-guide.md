# Development Guide

## Prerequisites

- **Python:** `3.12+`
- **Node.js:** `20.x+` (`npm 10+`)
- **Git**

## Local Setup

1. **Create virtual environment & install backend tools:**
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate      # Windows
   # source .venv/bin/activate # macOS/Linux
   pip install -r backend/requirements-dev.txt
   ```

2. **Configure environment files:**
   ```powershell
   copy .env.example backend\.env
   ```
   Leaving `DATABASE_URL` empty uses local SQLite (`backend/db.sqlite3`); leaving `EMAIL_HOST_USER` empty outputs verification OTPs to the terminal console.

3. **Run migrations & optional seed fixtures:**
   ```powershell
   python backend/manage.py migrate
   python backend/manage.py seed_phase01
   python backend/manage.py seed_marketplace_items
   ```
   *(Seed passwords default to placeholders configurable via `SEED_ADMIN_PASSWORD`, `SEED_STUDENT_PASSWORD`, and `SEED_TEST_PASSWORD`.)*

4. **Install frontend dependencies & run dev servers:**
   ```bash
   npm --prefix frontend install
   # Terminal 1
   python backend/manage.py runserver
   # Terminal 2
   npm --prefix frontend run dev
   ```

## Folder Conventions

- **Backend (`backend/apps/<domain>/`):**
  - `models.py`: Schema, constraints, indexes.
  - `serializers.py`: Input parsing, validation, response shaping.
  - `views.py`: Thin HTTP controllers mapping domain exceptions to HTTP status codes.
  - `services/`: Transactional business logic (keep heavy logic out of views).
  - `backend/apps/core/`: Shared upload validators and media URL helpers.
- **Frontend (`frontend/src/`):**
  - `services/`: Axios endpoint clients (`api.ts` handles JWT refresh queue).
  - `hooks/`: React Query hooks encapsulating cache keys and mutations.
  - `components/` & `pages/`: Presentation & route views with persistent `AppLayout`.

## Convenience Makefile Targets

Run `make help` from the repository root to use shortcuts (`make test`, `make lint`, `make test-concurrency`, `make build`, `make docker-up`).
