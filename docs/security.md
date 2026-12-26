# Security Architecture & Controls

RentTogether implements defense-in-depth across institutional identity, API authorization, cryptographic handovers, upload sanitization, and concurrency control.

## Security Controls Summary

| Domain | Implemented Control | Reference |
|---|---|---|
| **Institutional Boundary** | Domain whitelist verification + admin ID review before marketplace access | `apps/accounts/services.py`, `apps/accounts/permissions.py` |
| **Secret Management** | Fails fast (`ImproperlyConfigured`) if `DEBUG=False` with insecure `SECRET_KEY`; `.env` files gitignored | `config/settings.py`, `.gitignore` |
| **Brute-Force Protection** | `ScopedRateThrottle` (`auth_login: 15/min`, `auth_otp: 10/min`, `auth_register: 10/min`) | `apps/accounts/views.py`, `config/settings.py` |
| **OTP & Handover Crypto** | Salted hashed `EmailOTP` (`5m` TTL, max attempts); HMAC-SHA256 hashed handover OTP/QR tokens verified via `hmac.compare_digest` | `apps/accounts/models.py`, `apps/bookings/services/handover_service.py` |
| **Sensitive Log Hygiene** | OTP debug prints suppressed in production; production 500 handler masks stack traces | `apps/accounts/services.py`, `config/exceptions.py` |
| **PII Minimization** | Unauthenticated `/profiles/verification-status/` omits roll numbers and ID card URLs; public peer profiles exclude email, phone, and roll number | `apps/profiles/views.py`, `apps/profiles/serializers.py` |
| **File Upload Validation** | Centralized `validate_uploaded_image`: `5 MB` cap + extension allowlist (`.jpg/.jpeg/.png/.webp`) + MIME allowlist + Pillow `Image.verify()` | `apps/core/validators.py` |
| **XSS / URL Injection Prevention** | `validate_safe_image_url` restricts evidence/image URLs to `http(s)://` or `/media/` paths | `apps/core/validators.py`, `apps/bookings/serializers.py`, `apps/administration/serializers.py` |
| **Tenant Isolation** | Marketplace, listing, availability, and booking endpoints validate college membership across caller and resource owner | `apps/marketplace/services/marketplace_service.py`, `apps/availability/views.py` |
| **CORS & Security Headers** | Explicit Vercel/Render allowlists, `HSTS`, `X_FRAME_OPTIONS = 'DENY'`, `SECURE_CONTENT_TYPE_NOSNIFF`, secure cookies in production | `config/settings.py` |
| **Race-Condition Safety** | Atomic transactions with `SELECT ... FOR UPDATE` prevent double-booking and concurrent handover replay | `apps/bookings/services/booking_service.py` |
