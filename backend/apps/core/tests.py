import io
from datetime import date, timedelta
from decimal import Decimal
from PIL import Image
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import College, User
from apps.core.validators import validate_uploaded_image, validate_safe_image_url
from apps.listings.models import Item
from apps.marketplace.models import Category
from apps.bookings.models import Booking
from apps.profiles.models import StudentVerification


def _make_valid_jpeg(name: str = "valid.jpg") -> SimpleUploadedFile:
    buf = io.BytesIO()
    Image.new("RGB", (60, 60), color="teal").save(buf, "JPEG")
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type="image/jpeg")


class SecurityAndHardeningTests(APITestCase):
    """
    Tests verifying security hardening, input validation, PII isolation,
    and error-handling invariants added across RentTogether.
    """

    def setUp(self):
        self.college_a = College.objects.create(
            name="Aditya University",
            code="ADITYA_SEC",
            domain_whitelist=["adityauniversity.in"],
            is_active=True,
        )
        self.college_b = College.objects.create(
            name="Other Institute",
            code="OTHER_SEC",
            domain_whitelist=["other.edu.in"],
            is_active=False,
        )
        self.owner_a = User.objects.create_user(
            email="owner.a@adityauniversity.in",
            password="StrongPassword123!",
            first_name="Owner",
            last_name="A",
            college=self.college_a,
            email_verified=True,
            is_college_verified=True,
        )
        self.renter_a = User.objects.create_user(
            email="renter.a@adityauniversity.in",
            password="StrongPassword123!",
            first_name="Renter",
            last_name="A",
            college=self.college_a,
            email_verified=True,
            is_college_verified=True,
        )
        self.user_b = User.objects.create_user(
            email="student.b@other.edu.in",
            password="StrongPassword123!",
            first_name="Student",
            last_name="B",
            college=self.college_b,
            email_verified=True,
            is_college_verified=True,
        )
        self.category = Category.objects.create(name="SecTools", slug="sec-tools", is_active=True)
        self.item_a = Item.objects.create(
            owner=self.owner_a,
            category=self.category,
            title="Casio fx-991CW",
            description="Scientific calculator",
            original_price=Decimal("1595.00"),
            rental_price_per_day=Decimal("30.00"),
            security_deposit=Decimal("0.00"),
            condition=Item.CONDITION_LIKE_NEW,
            pickup_location="Library",
            status=Item.STATUS_ACTIVE,
            is_published=True,
        )

    def test_upload_validator_blocks_spoofed_non_image_payload(self):
        spoofed = SimpleUploadedFile("fake.jpg", b"<html><script>alert(1)</script></html>", content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_uploaded_image(spoofed, max_mb=5, label="Test upload")

        wrong_ext = SimpleUploadedFile("shell.php", b"\xff\xd8\xff\xe0", content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_uploaded_image(wrong_ext, max_mb=5, label="Test upload")

        valid = _make_valid_jpeg()
        validate_uploaded_image(valid, max_mb=5, label="Test upload")
        self.assertEqual(valid.tell(), 0)

    def test_safe_image_url_validator_blocks_xss_schemes(self):
        with self.assertRaises(ValidationError):
            validate_safe_image_url("javascript:alert(document.cookie)")
        with self.assertRaises(ValidationError):
            validate_safe_image_url("data:text/html,<script>alert(1)</script>")

        self.assertEqual(validate_safe_image_url("https://res.cloudinary.com/demo/image/upload/v1/a.webp"), "https://res.cloudinary.com/demo/image/upload/v1/a.webp")
        self.assertEqual(validate_safe_image_url("/media/items/photo.jpg"), "/media/items/photo.jpg")

    def test_verification_status_hides_pii_when_unauthenticated(self):
        StudentVerification.objects.create(
            user=self.renter_a,
            college=self.college_a,
            roll_number="24SECRET01",
            department="CSE",
            year_of_study=2,
            id_card_url="https://res.cloudinary.com/demo/private_id.jpg",
            verification_status=StudentVerification.STATUS_PENDING,
        )
        res = self.client.get("/api/v1/profiles/verification-status/", {"email": self.renter_a.email})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["verification_status"], "PENDING")
        self.assertNotIn("roll_number", res.data)
        self.assertNotIn("id_card_url", res.data)
        self.assertNotIn("id_card_image", res.data)

        self.client.force_authenticate(user=self.renter_a)
        auth_res = self.client.get("/api/v1/profiles/verification-status/")
        self.assertEqual(auth_res.status_code, status.HTTP_200_OK)
        self.assertEqual(auth_res.data["roll_number"], "24SECRET01")

    def test_marketplace_invalid_price_query_returns_400_not_500(self):
        self.client.force_authenticate(user=self.renter_a)
        res = self.client.get("/api/v1/marketplace/items/", {"min_price": "invalid-decimal"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_availability_check_blocks_cross_college_access(self):
        self.client.force_authenticate(user=self.user_b)
        start = str(date.today() + timedelta(days=1))
        end = str(date.today() + timedelta(days=2))
        res = self.client.get(
            f"/api/v1/availability/items/{self.item_a.id}/check/",
            {"start_date": start, "end_date": end},
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_dispute_blocked_for_pending_booking_and_xss_evidence_url(self):
        booking = Booking.objects.create(
            item=self.item_a,
            item_title=self.item_a.title,
            owner=self.owner_a,
            renter=self.renter_a,
            start_date=date.today() + timedelta(days=2),
            end_date=date.today() + timedelta(days=4),
            total_days=2,
            daily_rate=Decimal("30.00"),
            total_rental_fee=Decimal("60.00"),
            status=Booking.STATUS_PENDING_APPROVAL,
        )
        self.client.force_authenticate(user=self.renter_a)
        res_pending = self.client.post(
            "/api/v1/disputes/",
            {
                "booking_id": str(booking.id),
                "issue_type": "DAMAGED_ITEM",
                "description": "Premature dispute on pending request",
            },
            format="json",
        )
        self.assertEqual(res_pending.status_code, status.HTTP_400_BAD_REQUEST)

        booking.status = Booking.STATUS_ACTIVE
        booking.save()
        res_xss = self.client.post(
            "/api/v1/disputes/",
            {
                "booking_id": str(booking.id),
                "issue_type": "DAMAGED_ITEM",
                "description": "Screen scratched",
                "evidence_image_urls": ["javascript:alert(1)"],
            },
            format="json",
        )
        self.assertEqual(res_xss.status_code, status.HTTP_400_BAD_REQUEST)

    def test_profile_update_cannot_forge_avatar_url(self):
        self.client.force_authenticate(user=self.renter_a)
        res = self.client.patch(
            reverse("profile-me"),
            {"bio": "Updated bio", "avatar_url": "https://evil.example/payload.png"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.renter_a.profile.refresh_from_db()
        self.assertEqual(self.renter_a.profile.bio, "Updated bio")
        self.assertEqual(self.renter_a.profile.avatar_url, "")
