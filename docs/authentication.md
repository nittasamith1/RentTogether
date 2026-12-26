# Authentication & Verification Workflow

RentTogether enforces a **two-stage institutional verification model** paired with **SimpleJWT** access/refresh token rotation.

## Onboarding & Verification Flow

```mermaid
sequenceDiagram
    actor Student
    participant SPA as React Login/Register
    participant API as Accounts API
    participant CDN as Cloudinary CDN
    participant Admin as Campus Admin Portal

    Student->>SPA: Register (institutional email + roll no + ID card)
    SPA->>API: POST /api/v1/auth/register/
    API->>API: Validate email domain against active College whitelist
    API->>API: Validate ID image (extension, MIME, Pillow header)
    API->>CDN: Upload ID card asset
    API->>Student: Dispatch 6-digit Email OTP (5m TTL, SHA hashed)
    Student->>API: POST /api/v1/auth/verify-email/ (email, otp)
    API-->>SPA: HTTP 200 (JWT access + refresh, is_college_verified=False)
    SPA->>SPA: Route to VerificationPendingPage
    Admin->>API: POST /api/v1/admin/verifications/<id>/approve/
    API-->>Admin: StudentVerification = VERIFIED, User.is_college_verified = True
    Student->>API: POST /api/v1/auth/login/
    API-->>SPA: HTTP 200 (Full Student Marketplace Access)
```

## Token Lifecycle & Frontend Refresh Queue

- **Access Token TTL:** `60 minutes` (`HS256`, `Authorization: Bearer <token>`).
- **Refresh Token TTL:** `7 days` (`ROTATE_REFRESH_TOKENS=True`, `BLACKLIST_AFTER_ROTATION=True`).
- **Concurrency-Safe Client Refresh (`frontend/src/services/api.ts`):**
  When parallel API requests fail with `401 Unauthorized` due to an expired access token, an `isRefreshing` mutex holds queued requests in `failedQueue`, executes a single `POST /api/v1/auth/token/refresh/` request, updates credentials, and replays all waiting promises seamlessly.
- **Scoped Brute-Force Rate Limiting:**
  - `auth_login`: `15/minute`
  - `auth_register`: `10/minute`
  - `auth_otp` (verify, resend, password reset): `10/minute`

## Privacy Guardrail on Verification Status

- Authenticated requests to `/api/v1/profiles/verification-status/` return the calling student's own `StudentVerificationSerializer` record.
- Unauthenticated polling (for pending/rejected login redirects) accepts `?email=...` and returns **only** `verification_status`, `rejection_reason` (if rejected), and `college_name` — omitting `roll_number`, `id_card_url`, `id_card_image`, and student contact info.
