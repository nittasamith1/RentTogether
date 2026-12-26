# API Documentation

Base URL (Production): `https://renttogether.onrender.com`  
Base URL (Local Dev): `http://localhost:8000`  
Authentication: `Authorization: Bearer <access_token>` (SimpleJWT)

## Health & System Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/health/` | Public | Lightweight liveness probe (`0` DB queries) |
| `GET` | `/api/v1/health/` | Public | Readiness probe verifying PostgreSQL connectivity & active college |
| `GET` | `/api/v1/colleges/active/` | Public | Active college tenant metadata & allowed domains |

## Authentication (`/api/v1/auth/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/auth/register/` | Public | Register student with institutional email & student ID image (`multipart/form-data`) |
| `POST` | `/api/v1/auth/verify-email/` | Public | Validate 6-digit email OTP and receive initial JWT pair |
| `POST` | `/api/v1/auth/resend-otp/` | Public | Re-issue 6-digit OTP (`60s` cooldown enforced) |
| `POST` | `/api/v1/auth/login/` | Public | Authenticate verified student or campus administrator |
| `POST` | `/api/v1/auth/token/refresh/` | Public | Rotate JWT refresh token and obtain fresh access token |
| `POST` | `/api/v1/auth/logout/` | JWT | Blacklist refresh token |
| `POST` | `/api/v1/auth/password-reset/` | Public | Request 6-digit password reset OTP |
| `POST` | `/api/v1/auth/password-reset/confirm/` | Public | Confirm OTP and reset password |

## Marketplace & Listings

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/v1/marketplace/categories/` | Verified Student | Active categories with per-college eligible counts |
| `GET` | `/api/v1/marketplace/items/` | Verified Student | Paginated search & filter (`search`, `category`, `min_price`, `max_price`, `condition`, `availability`, `sort`) |
| `GET` | `/api/v1/marketplace/items/<uuid>/` | Verified Student | Full item detail, gallery, owner reputation, related items |
| `GET` | `/api/v1/marketplace/popular/` | Verified Student | Most popular active campus gear |
| `GET/POST/DELETE` | `/api/v1/marketplace/wishlist/` | Verified Student | View, toggle, or clear wishlisted items |
| `POST` | `/api/v1/listings/create/` | Verified Student | Publish listing (`multipart/form-data` images + pricing + fraud evaluation) |
| `GET` | `/api/v1/listings/my-listings/` | Verified Student | Owner inventory with active/paused stats |
| `GET/PATCH/DELETE` | `/api/v1/listings/<uuid>/` | Owner | Retrieve, update, or soft-delete listing |
| `PATCH` | `/api/v1/listings/<uuid>/status/` | Owner | Toggle `ACTIVE` / `PAUSED` visibility |
| `GET` | `/api/v1/listings/<uuid>/rental-history/` | Owner | Historical & active bookings for owned item |
| `POST` | `/api/v1/ai/predict-price/` | Public | Fair daily/weekly rental price suggestion (`confidence_score`, `pricing_status`) |
| `GET` | `/api/v1/ai/recommendations/personalized/` | Authenticated | Department & curriculum-aware item recommendations |

## Availability & Bookings

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/v1/availability/items/<uuid>/` | Authenticated | Privacy-safe unavailable intervals for item |
| `GET` | `/api/v1/availability/items/<uuid>/check/` | Authenticated | Pre-flight `[start, end)` availability check |
| `POST` | `/api/v1/availability/items/<uuid>/blocks/` | Owner | Create `OWNER_UNAVAILABLE` or `MAINTENANCE` block |
| `GET` | `/api/v1/availability/my-calendar/` | Authenticated | Owner calendar schedule across all listings |
| `POST` | `/api/v1/bookings/create/` | Verified Student | Create atomic reservation (`409 Conflict` on overlap) |
| `GET` | `/api/v1/bookings/my-rentals/` | Authenticated | Borrowed bookings (`?status=`, `?search=`) |
| `GET` | `/api/v1/bookings/my-requests/` | Authenticated | Incoming lender requests (`?status=`, `?search=`) |
| `POST` | `/api/v1/bookings/<uuid>/accept/` | Owner | Approve rental request |
| `POST` | `/api/v1/bookings/<uuid>/reject/` | Owner | Decline rental request |
| `POST` | `/api/v1/bookings/<uuid>/confirm-cash/` | Participant | Dual in-person cash payment confirmation |
| `GET` | `/api/v1/bookings/<uuid>/handover-pass/` | Participant | Ephemeral 6-digit OTP & signed QR pass |
| `POST` | `/api/v1/bookings/<uuid>/verify-pickup/` | Renter | Confirm pickup -> `ACTIVE` |
| `POST` | `/api/v1/bookings/<uuid>/verify-return/` | Owner | Confirm return handback -> `RETURNED_PENDING_INSPECTION` |
| `POST` | `/api/v1/bookings/<uuid>/inspection/complete/` | Owner | Finalize rental -> `COMPLETED` |

## Profiles, Sustainability, Disputes & Admin

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET/PATCH` | `/api/v1/profiles/me/` | Authenticated | Retrieve or update student profile |
| `GET` | `/api/v1/profiles/<uuid>/` | Authenticated | Public peer profile & reputation |
| `GET` | `/api/v1/profiles/verification-status/` | Public / Auth | Verification status (PII omitted when unauthenticated) |
| `POST` | `/api/v1/profiles/verification/resubmit/` | Authenticated | Upload new student ID card after rejection |
| `POST` | `/api/v1/profiles/reviews/` | Participant | Submit bidirectional owner/renter rating |
| `GET` | `/api/v1/sustainability/my-impact/` | Authenticated | Verified user savings, e-waste avoided & contribution % |
| `GET` | `/api/v1/sustainability/campus-impact/` | Public | Aggregate university sustainability metrics |
| `GET/POST` | `/api/v1/disputes/` | Participant | Raise or list booking disputes |
| `GET/POST` | `/api/v1/admin/verifications/` | Admin (`is_staff`) | Inspect queue & approve/reject student IDs |
| `GET/POST` | `/api/v1/admin/disputes/` | Admin (`is_staff`) | Review and adjudicate campus disputes |
| `GET` | `/api/v1/admin/platform-analytics/` | Admin (`is_staff`) | Platform student, listing, and volume analytics |

## Standardized Error Envelope

Handled by `backend/config/exceptions.py`:

```json
{
  "detail": "Item is already unavailable for requested interval.",
  "code": "CONFLICT"
}
```
