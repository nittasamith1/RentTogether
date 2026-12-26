# Deployment Guide

RentTogether runs as a split production stack across **Vercel** (frontend CDN), **Render** (Django + Gunicorn web service), **Neon Serverless PostgreSQL**, and **Cloudinary CDN**.

## Cloud Topology

| Layer | Provider | Configuration File |
|---|---|---|
| Frontend SPA | Vercel | `frontend/vercel.json`, `vercel.json` |
| Backend REST API | Render | `render.yaml`, `build.sh`, `backend/gunicorn.conf.py` |
| Primary Database | Neon PostgreSQL 18 | `DATABASE_URL` (`sslmode=require`) |
| Media Storage CDN | Cloudinary | `CLOUDINARY_URL` / `CLOUDINARY_CLOUD_NAME` |
| Local Container Stack | Docker Compose | `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile` |

## Required Production Environment Variables (Backend)

| Variable | Requirement | Purpose |
|---|---|---|
| `SECRET_KEY` | **Required (non-insecure)** | Django cryptographic signing & HMAC handover hashing (`ImproperlyConfigured` raised if insecure when `DEBUG=False`) |
| `DEBUG` | `False` | Disables raw exception tracebacks and `dev_otp` debug fields |
| `ALLOWED_HOSTS` | Required | Exact production hostnames (`renttogether.onrender.com`) |
| `DATABASE_URL` | Required | Neon PostgreSQL connection string (`sslmode=require`) |
| `CLOUDINARY_URL` (or Name/Key/Secret) | Required | Persistent image CDN for ID cards and listings |
| `CORS_ALLOWED_ORIGINS` | Required | `https://renttogether.vercel.app` |
| `CSRF_TRUSTED_ORIGINS` | Required | `https://renttogether.vercel.app,https://renttogether.onrender.com` |
| `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | Optional | SMTP dispatch for OTP verification & alerts |

## Gunicorn & Container Memory Tuning (`backend/gunicorn.conf.py`)

- `workers = 2`, `threads = 4`, `worker_class = "gthread"` — keeps RAM under 300 MB for Render's 512 MB tier.
- `preload_app = True` — enables Copy-on-Write sharing across threads.
- `max_requests = 1000` (`jitter = 100`) — gracefully recycles workers to prevent memory fragmentation.
- `healthCheckPath: "/health/"` executes zero database queries so cold starts and container probes remain instant; `/api/v1/health/` verifies live database readiness.

## Docker Compose Local Production Simulation

```bash
cp .env.example backend/.env
docker compose up --build
```

- Frontend Nginx container: `http://localhost:5173` (serves gzip-compressed build + proxies `/api/` to backend)
- Backend Gunicorn container: `http://localhost:8000`

## Scheduled Cleanup Maintenance

Expired booking blocks clean up lazily on every availability lookup (`AvailabilityService.cleanup_expired_holds`). For periodic archived notification/history pruning, invoke:

```bash
python backend/manage.py cleanup_expired_history
```
