from typing import Optional


def format_media_url(url: Optional[str], request=None) -> str:
    """
    Normalizes media URLs across Cloudinary, local /media/, and absolute requests.
    """
    if not url:
        return ""
    if url.startswith(("http://", "https://", "data:", "blob:")):
        return url
    if request:
        return request.build_absolute_uri(url)
    return url


def resolve_item_primary_image_url(item, request=None) -> str:
    """
    Resolves an Item's primary image URL without triggering N+1 queries when
    `images` is already prefetched onto the instance.
    """
    if not item:
        return ""

    url = getattr(item, "primary_image_url", "") or ""
    if not url:
        prefetched = getattr(item, "_prefetched_objects_cache", {})
        if "images" in prefetched:
            images = prefetched["images"]
            first_img = next((img for img in images if img.is_primary), None) or (
                images[0] if images else None
            )
        else:
            first_img = item.images.filter(is_primary=True).first() or item.images.first()
        if first_img:
            url = first_img.image_url

    return format_media_url(url, request)
