import os
from PIL import Image, UnidentifiedImageError
from django.core.exceptions import ValidationError

ALLOWED_IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
ALLOWED_IMAGE_CONTENT_TYPES = ("image/jpeg", "image/jpg", "image/png", "image/webp")


def validate_uploaded_image(file_obj, max_mb: int = 5, label: str = "Image") -> None:
    """
    Validates uploaded image size, extension, MIME content type, and authentic
    image header integrity via Pillow without altering the file read cursor.
    """
    if not file_obj:
        return

    max_bytes = max_mb * 1024 * 1024
    if file_obj.size > max_bytes:
        raise ValidationError(f"{label} file size must not exceed {max_mb} MB.")

    filename = getattr(file_obj, "name", "") or ""
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            f"{label} format not supported for '{filename}'. Allowed: JPEG, PNG, WebP."
        )

    content_type = (getattr(file_obj, "content_type", "") or "").lower()
    if content_type and content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
        raise ValidationError(
            f"{label} MIME type '{content_type}' is not allowed. Allowed: JPEG, PNG, WebP."
        )

    try:
        if hasattr(file_obj, "seek"):
            file_obj.seek(0)
        with Image.open(file_obj) as img:
            img.verify()
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValidationError(f"{label} does not contain valid image data.")
    finally:
        if hasattr(file_obj, "seek"):
            file_obj.seek(0)


def validate_safe_image_url(value: str) -> str:
    """
    Ensures stored image URLs use http(s) or relative /media/ paths, rejecting
    unsafe URI schemes such as javascript: or arbitrary HTML data URIs.
    """
    cleaned = (value or "").strip()
    if not cleaned:
        raise ValidationError("Image URL cannot be empty.")

    lowered = cleaned.lower()
    if lowered.startswith(("https://", "http://", "/media/")):
        return cleaned

    raise ValidationError(
        "Image URL must be a valid HTTP(S) URL or a /media/ asset path."
    )
