# Database Design

RentTogether uses **Neon Serverless PostgreSQL 18** in production (via `dj-database-url` with SSL, `conn_max_age=600`, `CONN_HEALTH_CHECKS=True`, and `DISABLE_SERVER_SIDE_CURSORS=True`) and falls back to local **SQLite** when `DATABASE_URL` is unset or during unit tests.

## Entity Relationship Diagram

```mermaid
erDiagram
    College ||--o{ User : "belongs to"
    College ||--o{ StudentVerification : "verifies"
    User ||--|| StudentProfile : "has profile"
    User ||--o| StudentVerification : "submits ID"
    User ||--o{ EmailOTP : "receives OTP"
    User ||--o{ Item : "owns"
    Category ||--o{ Item : "categorizes"
    Item ||--o{ ItemImage : "has gallery"
    Item ||--o{ ItemAvailabilityBlock : "reserves slots"
    Item ||--o{ Booking : "booked via"
    User ||--o{ Booking : "rents (renter)"
    User ||--o{ Booking : "lends (owner)"
    Booking ||--o{ BookingStatusHistory : "audits transitions"
    Booking ||--o| HandoverVerification : "OTP/QR hashes"
    Booking ||--o{ HandoverEvidence : "condition photos"
    Booking ||--o{ StudentReview : "bidirectional reviews"
    Booking ||--o{ Dispute : "escalations"
    User ||--o{ Wishlist : "bookmarks"
    User ||--o{ Notification : "receives alerts"
    Item ||--o{ FraudAlert : "risk flags"
```

## Core Constraints & Half-Open Interval Design

- **Half-Open Reservation Boundaries `[start_datetime, end_datetime)`:**
  All `ItemAvailabilityBlock` and `Booking` intervals treat `start` as inclusive and `end` as exclusive, allowing consecutive same-day turnover (`[D1, D2)` followed by `[D2, D3)`) without artificial buffer gaps.
- **Database Integrity Constraints:**
  - `ItemAvailabilityBlock`: `CheckConstraint(start_date__lt=F('end_date'), name='check_avail_start_before_end')`.
  - PostgreSQL GiST exclusion constraint migrations (`0002`, `0004` in `apps/availability/migrations/`) enforce non-overlapping `tsrange` blocks where supported on PostgreSQL.
  - Unique constraints on `User.email`, `College.code`, `Booking.booking_code`, `Category.slug`, and `(user, item)` in `Wishlist`.
- **Single-Table Tenant Keys:**
  `User.college` links every user, item, verification record, and marketplace query to the active institution so multi-college expansion requires zero destructive migrations.

## Performance Indexes

| Table | Indexed Columns | Purpose |
|---|---|---|
| `bookings_booking` | `(owner, status)`, `(renter, status)`, `(item, status)` | Owner/renter dashboards & active rental lookups |
| `bookings_booking` | `(start_date, end_date)`, `(start_datetime, end_datetime)` | Half-open schedule overlap filtering |
| `bookings_booking` | `booking_code`, `status`, `approval_deadline`, `payment_deadline` | Search & deadline sweep queries |
| `availability_itemavailabilityblock` | `(item, start_date, end_date)`, `(item, start_datetime, end_datetime)` | Overlap collision detection |
| `availability_itemavailabilityblock` | `(reason, expires_at)` | Fast cleanup of expired reservation holds |
| `listings_item` | `(status, is_published)`, `(category, rental_price_per_day)`, `(owner, status)` | Marketplace discovery & price sorting |
