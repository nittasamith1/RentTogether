from rest_framework import serializers
from apps.core.media import format_media_url, resolve_item_primary_image_url
from apps.marketplace.models import Category, Wishlist
from apps.listings.models import Item, ItemImage
from apps.profiles.services.reputation_service import get_reputation_badge


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for marketplace categories, including the number of eligible items
    available within the requesting student's college.
    """
    eligible_item_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'icon_name',
            'image_url',
            'display_order',
            'eligible_item_count',
        ]

    def get_eligible_item_count(self, obj) -> int:
        request = self.context.get('request')
        if request and request.user and request.user.is_authenticated and request.user.college_id:
            from django.utils import timezone
            from apps.availability.models import ItemAvailabilityBlock

            today = timezone.now().date()
            owner_blocked_item_ids = ItemAvailabilityBlock.objects.filter(
                reason__in=[
                    ItemAvailabilityBlock.REASON_OWNER_UNAVAILABLE,
                    ItemAvailabilityBlock.REASON_MAINTENANCE
                ],
                end_date__gt=today
            ).values_list('item_id', flat=True)

            return obj.items.filter(
                owner__college_id=request.user.college_id,
                status=Item.STATUS_ACTIVE,
                is_published=True
            ).exclude(
                owner_id=request.user.id
            ).exclude(
                id__in=owner_blocked_item_ids
            ).count()
        return 0


class ItemImageSerializer(serializers.ModelSerializer):
    """
    Gallery photo serializer.
    """
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ItemImage
        fields = ['id', 'image_url', 'is_primary', 'display_order']

    def get_image_url(self, obj) -> str:
        request = self.context.get('request')
        return format_media_url(obj.image_url, request)


class MarketplaceItemSummarySerializer(serializers.ModelSerializer):
    """
    Summary serializer for marketplace cards and search result grids.
    """
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    category_icon = serializers.CharField(source='category.icon_name', read_only=True)
    short_description = serializers.SerializerMethodField()
    availability_status = serializers.SerializerMethodField()
    completed_rental_count = serializers.SerializerMethodField()
    is_wishlisted = serializers.SerializerMethodField()
    owner = serializers.SerializerMethodField()
    hourly_rental_price = serializers.SerializerMethodField()
    security_deposit = serializers.SerializerMethodField()
    primary_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Item
        fields = [
            'id',
            'title',
            'short_description',
            'primary_image_url',
            'category_name',
            'category_slug',
            'category_icon',
            'condition',
            'brand',
            'model_name',
            'daily_rental_price',
            'hourly_rental_price',
            'security_deposit',
            'availability_status',
            'completed_rental_count',
            'is_wishlisted',
            'pickup_locations',
            'owner',
            'created_at',
        ]

    def get_security_deposit(self, obj) -> str:
        # Version 1 platform strictly enforces zero security deposit for students
        return "0.00"

    def get_primary_image_url(self, obj) -> str:
        return resolve_item_primary_image_url(obj, self.context.get('request'))

    def get_hourly_rental_price(self, obj) -> str:
        from decimal import Decimal
        daily = obj.rental_price_per_day
        if daily:
            return str((Decimal(str(daily)) / Decimal('24')).quantize(Decimal('0.01')))
        return "0.00"

    def get_short_description(self, obj) -> str:
        desc = obj.description or ''
        return desc[:120] + ('...' if len(desc) > 120 else '')

    def get_availability_status(self, obj) -> str:
        # Fast in-memory check avoiding N+1 database roundtrips
        if hasattr(obj, 'availability_status'):
            return str(obj.availability_status)
        return "AVAILABLE" if obj.status == Item.STATUS_ACTIVE else "RENTED"

    def get_completed_rental_count(self, obj) -> int:
        # Read pre-aggregated rental_count from Item record (0 DB queries)
        return getattr(obj, 'rental_count', 0)

    def get_is_wishlisted(self, obj) -> bool:
        if hasattr(obj, 'is_wishlisted'):
            return bool(obj.is_wishlisted)
        request = self.context.get('request')
        if request and request.user and request.user.is_authenticated:
            # Cache the user's wishlisted item ID set for the lifetime of this request
            if 'user_wishlist_ids' not in self.context:
                self.context['user_wishlist_ids'] = set(
                    str(uid) for uid in Wishlist.objects.filter(
                        user=request.user
                    ).values_list('item_id', flat=True)
                )
            return str(obj.id) in self.context['user_wishlist_ids']
        return False

    def get_owner(self, obj) -> dict:
        # Utilize already-joined owner__profile from select_related (0 extra DB queries)
        profile = getattr(obj.owner, 'profile', None)
        owner_score = getattr(profile, 'reputation_as_owner', None)
        score = float(owner_score) if owner_score is not None else 5.0
        lent_count = getattr(profile, 'total_items_lent', 0)
        badge = get_reputation_badge(owner_score, lent_count or (1 if score else 0))
        dept = getattr(profile, 'department', '')
        year = getattr(profile, 'year_of_study', 1) or 1
        display_name = obj.owner.get_full_name() or obj.owner.username or "Student"
        return {
            "id": str(obj.owner.id),
            "display_name": display_name,
            "avatar": getattr(profile, 'avatar_url', ''),
            "reputation": score,
            "badge": badge,
            "review_count": lent_count,
            "department": dept,
            "year_of_study": year,
        }


class MarketplaceItemDetailSerializer(MarketplaceItemSummarySerializer):
    """
    Comprehensive serializer for single resource inspection.
    Includes gallery images, full specs, rental duration, and related resources.
    """
    images = ItemImageSerializer(many=True, read_only=True)
    related_items = serializers.SerializerMethodField()
    is_own_item = serializers.SerializerMethodField()

    class Meta(MarketplaceItemSummarySerializer.Meta):
        fields = MarketplaceItemSummarySerializer.Meta.fields + [
            'description',
            'original_purchase_price',
            'min_rental_days',
            'max_rental_days',
            'images',
            'related_items',
            'is_own_item',
        ]

    def get_related_items(self, obj):
        related_qs = self.context.get('related_items', [])
        return MarketplaceItemSummarySerializer(related_qs, many=True, context=self.context).data

    def get_is_own_item(self, obj) -> bool:
        request = self.context.get('request')
        if request and request.user and request.user.is_authenticated:
            return request.user.id == obj.owner_id
        return False
