"""
RentTogether — Concurrency & Anti-Double-Booking Load Benchmark
===============================================================
Simulates 50 simultaneous HTTP booking requests targeting the exact same item
and overlapping date range using ThreadPoolExecutor + threading.Barrier.

Verifies that transactional row-level locking (`select_for_update` on PostgreSQL
and re-entrant per-item concurrency serialization on SQLite) guarantees:
  - Exactly 1 booking succeeds (HTTP 201 Created)
  - Remaining 49 conflicting requests fail cleanly (HTTP 409 Conflict)
  - 0 double-bookings in the database
  - Captures total wall-clock execution time and p50 / p95 / max latency.

Usage (from project root):
    .venv/Scripts/python.exe backend/tests/benchmark_concurrency.py
"""

import os
import sys
import math
import time
import tempfile
import threading
import statistics
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

# Resolve backend/ onto sys.path before configuring Django
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Configure an isolated temporary SQLite database before django.setup() so
# running this benchmark never touches production Neon PostgreSQL or db.sqlite3.
_TEMP_DB_HANDLE = None
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

_IS_STANDALONE = __name__ == "__main__"
if _IS_STANDALONE:
    _TEMP_DB_HANDLE = tempfile.NamedTemporaryFile(prefix="rt_conc_bench_", suffix=".sqlite3", delete=False)
    _TEMP_DB_PATH = _TEMP_DB_HANDLE.name
    _TEMP_DB_HANDLE.close()
    # Prevent config.settings from loading remote DATABASE_URL during local benchmark
    os.environ["DATABASE_URL"] = ""

import django  # noqa: E402
django.setup()

from django.conf import settings  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import close_old_connections, connection, connections  # noqa: E402
from django.test import TransactionTestCase  # noqa: E402
from django.utils import timezone  # noqa: E402
from rest_framework.test import APIClient  # noqa: E402

if _IS_STANDALONE:
    db_cfg = {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": _TEMP_DB_PATH,
        "OPTIONS": {"timeout": 30},
    }
    connections.close_all()
    if "settings" in connections.__dict__:
        del connections.__dict__["settings"]
    settings.DATABASES["default"] = db_cfg
    connections.databases["default"] = db_cfg
    connection.settings_dict.update(db_cfg)
    connection.close()
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    settings.REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = []
    # Force email notifications to console in-memory during benchmark
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

from apps.accounts.models import College, User  # noqa: E402
from apps.availability.models import ItemAvailabilityBlock  # noqa: E402
from apps.bookings.models import Booking  # noqa: E402
from apps.listings.models import Item  # noqa: E402
from apps.marketplace.models import Category  # noqa: E402


def _percentile(sorted_values, pct: float) -> float:
    if not sorted_values:
        return 0.0
    k = (len(sorted_values) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_values[int(k)]
    return sorted_values[f] * (c - k) + sorted_values[c] * (k - f)


def execute_concurrency_benchmark(num_requests: int = 50) -> dict:
    """
    Executes `num_requests` synchronized concurrent POST /api/v1/bookings/create/
    requests for the identical item and overlapping rental dates.
    """
    college, _ = College.objects.get_or_create(
        code="ADITYA_BENCH",
        defaults={
            "name": "Aditya University Benchmark",
            "domain_whitelist": ["adityauniversity.in"],
            "is_active": True,
        },
    )
    category, _ = Category.objects.get_or_create(
        slug="calculators-bench",
        defaults={"name": "Calculators", "icon_name": "Calculator", "is_active": True},
    )

    owner = User.objects.create_user(
        email="bench_owner@adityauniversity.in",
        username="bench_owner",
        password="TestPassword123!",
        first_name="Bench",
        last_name="Owner",
        college=college,
        email_verified=True,
        is_college_verified=True,
    )

    item = Item.objects.create(
        owner=owner,
        category=category,
        title="Casio fx-991CW Scientific Calculator (Concurrency Target)",
        description="Benchmark target item for concurrency lock validation.",
        original_price=Decimal("1595.00"),
        rental_price_per_day=Decimal("35.00"),
        security_deposit=Decimal("0.00"),
        min_rental_days=1,
        max_rental_days=14,
        item_age_months=6,
        condition="LIKE_NEW",
        pickup_location="Central Library",
        status=Item.STATUS_ACTIVE,
        is_published=True,
    )

    # Pre-create 50 distinct verified student renters so authentication/user checks
    # don't artificially mask per-item concurrency collisions.
    renters = []
    for idx in range(num_requests):
        renter = User.objects.create_user(
            email=f"bench_renter_{idx}@adityauniversity.in",
            username=f"bench_renter_{idx}",
            password="TestPassword123!",
            first_name=f"Student{idx}",
            last_name="Tester",
            college=college,
            email_verified=True,
            is_college_verified=True,
        )
        renters.append(renter)

    today = timezone.now().date()
    start_date = str(today + timedelta(days=2))
    end_date = str(today + timedelta(days=5))

    barrier = threading.Barrier(num_requests)

    def _submit_booking(renter_user):
        close_old_connections()
        client = APIClient()
        client.force_authenticate(user=renter_user)
        payload = {
            "item_id": str(item.id),
            "start_date": start_date,
            "end_date": end_date,
            "pickup_spot": "Central Library Steps",
        }
        # Synchronize all worker threads to maximize lock contention
        barrier.wait(timeout=15)
        t0 = time.perf_counter()
        try:
            response = client.post("/api/v1/bookings/create/", payload, format="json")
            latency_ms = (time.perf_counter() - t0) * 1000.0
            return {
                "status_code": response.status_code,
                "latency_ms": latency_ms,
                "detail": getattr(response, "data", {}),
            }
        finally:
            close_old_connections()

    results = []
    suite_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=num_requests) as pool:
        futures = [pool.submit(_submit_booking, r) for r in renters]
        for fut in as_completed(futures):
            results.append(fut.result())
    total_time_ms = (time.perf_counter() - suite_start) * 1000.0

    created_count = sum(1 for r in results if r["status_code"] == 201)
    conflict_count = sum(1 for r in results if r["status_code"] in (400, 409))
    strict_409_count = sum(1 for r in results if r["status_code"] == 409)
    unexpected = [r for r in results if r["status_code"] not in (201, 409)]

    latencies = sorted(r["latency_ms"] for r in results)
    db_bookings = Booking.objects.filter(item=item).count()
    db_blocks = ItemAvailabilityBlock.objects.filter(item=item).count()

    return {
        "db_vendor": connection.vendor,
        "total_requests": num_requests,
        "created_201": created_count,
        "conflict_409": strict_409_count,
        "rejected_total": conflict_count,
        "unexpected_responses": unexpected,
        "db_bookings_count": db_bookings,
        "db_blocks_count": db_blocks,
        "total_wall_time_ms": round(total_time_ms, 2),
        "mean_latency_ms": round(statistics.mean(latencies), 2),
        "p50_latency_ms": round(_percentile(latencies, 50), 2),
        "p95_latency_ms": round(_percentile(latencies, 95), 2),
        "max_latency_ms": round(max(latencies), 2),
    }


class AntiDoubleBookingConcurrencyTest(TransactionTestCase):
    """
    Django TransactionTestCase validating zero double-bookings under concurrent load.
    Skips multi-threaded HTTP flood only if SQLite is configured as unnamed `:memory:`.
    """

    def test_50_concurrent_booking_requests_allow_only_one(self):
        db_name = str(settings.DATABASES["default"].get("NAME", ""))
        if connection.vendor == "sqlite" and db_name == ":memory:":
            self.skipTest(
                "Unnamed SQLite :memory: cannot share across OS threads; "
                "run `python backend/tests/benchmark_concurrency.py` for full 50-thread test."
            )

        with self.settings(
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        ):
            summary = execute_concurrency_benchmark(num_requests=50)
            self.assertEqual(summary["created_201"], 1)
            self.assertEqual(summary["conflict_409"], 49)
            self.assertEqual(summary["unexpected_responses"], [])
            self.assertEqual(summary["db_bookings_count"], 1)
            self.assertEqual(summary["db_blocks_count"], 1)


def main():
    temp_db_file = Path(_TEMP_DB_PATH)
    assert str(connection.settings_dict["NAME"]) == _TEMP_DB_PATH, (
        f"Expected isolated temp DB {_TEMP_DB_PATH}, got {connection.settings_dict['NAME']}"
    )
    try:
        # Enable WAL mode on the isolated SQLite benchmark database for high concurrency
        with connection.cursor() as cursor:
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA synchronous=NORMAL;")

        print("Initializing isolated benchmark database schema...", flush=True)
        call_command("migrate", verbosity=0)

        print("Launching 50 concurrent booking threads against POST /api/v1/bookings/create/ ...", flush=True)
        summary = execute_concurrency_benchmark(num_requests=50)

        print("\n=== RentTogether Concurrency & Anti-Double-Booking Benchmark ===", flush=True)
        print(f"Database Backend       : {summary['db_vendor']}")
        print(f"Concurrent Threads     : {summary['total_requests']}")
        print(f"HTTP 201 Created       : {summary['created_201']}")
        print(f"HTTP 409 Conflict      : {summary['conflict_409']}")
        print(f"Unexpected Responses   : {len(summary['unexpected_responses'])}")
        print(f"DB Bookings Created    : {summary['db_bookings_count']}")
        print(f"DB Availability Blocks : {summary['db_blocks_count']}")
        print(f"Total Execution Time   : {summary['total_wall_time_ms']} ms")
        print(f"Mean Request Latency   : {summary['mean_latency_ms']} ms")
        print(f"p50 Request Latency    : {summary['p50_latency_ms']} ms")
        print(f"p95 Request Latency    : {summary['p95_latency_ms']} ms")
        print(f"Max Request Latency    : {summary['max_latency_ms']} ms")

        assert summary["created_201"] == 1, f"Expected 1 created booking, got {summary['created_201']}"
        assert summary["conflict_409"] == 49, (
            f"Expected 49 HTTP 409 conflicts, got {summary['conflict_409']} "
            f"(unexpected: {summary['unexpected_responses'][:3]})"
        )
        assert summary["db_bookings_count"] == 1, "Double booking detected in DB!"
        assert summary["db_blocks_count"] == 1, "Duplicate availability block detected in DB!"
        print("\nPASS: 50 concurrent requests -> 1 confirmed, 49 cleanly rejected (409 Conflict), 0 double-bookings.")
    finally:
        connection.close()
        for suffix in ("", "-wal", "-shm"):
            p = Path(f"{temp_db_file}{suffix}")
            if p.exists():
                try:
                    p.unlink()
                except OSError:
                    pass


if __name__ == "__main__":
    main()
