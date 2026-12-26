# Contributing to RentTogether

Thank you for contributing to **RentTogether**! This guide covers local development workflow, code quality rules, testing expectations, and pull request conventions.

## Development Workflow

1. **Fork and branch from `main`:**
   ```bash
   git checkout -b feat/short-descriptive-name
   ```
2. **Backend setup (Python 3.12+):**
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install -r backend/requirements-dev.txt
   python backend/manage.py migrate
   ```
3. **Frontend setup (Node.js 20+):**
   ```bash
   npm --prefix frontend install
   ```

## Code Quality Standards

- **Python / Django:**
  - Follow modular app boundaries (`models.py`, `serializers.py`, `views.py`, `services/`).
  - Run Ruff before committing: `python -m ruff check backend`
  - Never hardcode secrets, credentials, or API keys; always use `.env` and environment variables.
  - Guard concurrency-critical paths with `transaction.atomic()` and `select_for_update()`.
- **TypeScript / React:**
  - Maintain strict TypeScript compilation (`tsc --noEmit`).
  - Run ESLint & Prettier: `npm --prefix frontend run lint`
  - Keep API calls encapsulated inside `frontend/src/services/` and server-state queries inside `frontend/src/hooks/`.

## Testing Requirements

Every pull request must pass all automated checks without skipped or weakened assertions:

```bash
# Backend unit, API, and security tests
python backend/manage.py test apps

# 50-thread anti-double-booking concurrency benchmark
python backend/tests/benchmark_concurrency.py

# Frontend unit/component tests + production bundle check
npm --prefix frontend run test
npm --prefix frontend run build
```

## Commit Message Convention

Use Conventional Commits:
- `feat(scope): short summary`
- `fix(scope): short summary`
- `security(scope): short summary`
- `docs(scope): short summary`
- `test(scope): short summary`
- `refactor(scope): short summary`
