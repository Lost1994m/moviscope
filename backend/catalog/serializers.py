from django.utils import timezone
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import (
    Content,
    Favorite,
    Genre,
    PartnerLink,
    Partner,
    PartnerSite,
    PartnerSubscription,
    SUPPORTED_LANGUAGES,
    Watchlist,
    WatchlistItem,
)


SUPPORTED_LOCALE_CODES = {code for code, _ in SUPPORTED_LANGUAGES}


class LocalizedSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    synopsis = serializers.SerializerMethodField()
    locale_used = serializers.SerializerMethodField()
    genres = serializers.SerializerMethodField()

    def get_translation(self, obj):
        locale = self.context.get("locale", "en")
        translations = list(obj.translations.all())
        return next(
            (item for item in translations if item.language == locale),
            next((item for item in translations if item.language == "en"), None),
        )

    def get_title(self, obj):
        translation = self.get_translation(obj)
        return translation.title if translation else obj.original_title

    def get_synopsis(self, obj):
        translation = self.get_translation(obj)
        return translation.synopsis if translation else ""

    def get_locale_used(self, obj):
        translation = self.get_translation(obj)
        return translation.language if translation else "original"

    def get_genres(self, obj):
        locale = self.context.get("locale", "en")
        return [
            {
                "slug": genre.slug,
                "name": self._genre_name(genre, locale),
            }
            for genre in obj.genres.all()
            if genre.is_active
        ]

    @staticmethod
    def _genre_name(genre, locale):
        translations = list(genre.translations.all())
        translation = next(
            (item for item in translations if item.language == locale),
            next((item for item in translations if item.language == "en"), None),
        )
        return translation.name if translation else genre.slug


class ContentListSerializer(LocalizedSerializer):
    release_year = serializers.SerializerMethodField()

    class Meta:
        model = Content
        fields = (
            "id",
            "slug",
            "kind",
            "title",
            "original_title",
            "synopsis",
            "locale_used",
            "release_date",
            "release_year",
            "country_code",
            "rating",
            "poster_url",
            "is_demo",
            "genres",
        )

    def get_release_year(self, obj):
        return obj.release_date.year if obj.release_date else None


class ContentDetailSerializer(ContentListSerializer):
    backdrop_url = serializers.URLField(allow_blank=True)
    duration_minutes = serializers.IntegerField(allow_null=True)
    age_rating = serializers.CharField()
    trailers = serializers.SerializerMethodField()
    viewing_options = serializers.SerializerMethodField()
    seasons = serializers.SerializerMethodField()

    class Meta(ContentListSerializer.Meta):
        fields = ContentListSerializer.Meta.fields + (
            "backdrop_url",
            "duration_minutes",
            "age_rating",
            "trailers",
            "viewing_options",
            "seasons",
        )

    def get_trailers(self, obj):
        return [
            {
                "youtube_id": trailer.youtube_id,
                "embed_url": f"https://www.youtube-nocookie.com/embed/{trailer.youtube_id}",
                "source_url": trailer.url,
            }
            for trailer in obj.trailers.filter(is_active=True, is_official=True)
        ]

    def get_viewing_options(self, obj):
        now = timezone.now()
        links = (
            PartnerLink.objects.filter(
                content=obj,
                status=PartnerLink.Status.APPROVED,
                is_active=True,
                site__is_active=True,
                site__is_verified=True,
                site__partner__is_approved=True,
                site__partner__subscriptions__status=PartnerSubscription.Status.ACTIVE,
                site__partner__subscriptions__starts_at__lte=now,
                site__partner__subscriptions__ends_at__gt=now,
            )
            .select_related("site")
            .distinct()
        )
        return [
            {
                "site_name": link.site.name,
                "site_url": link.site.url,
                "destination_url": link.destination_url,
                "language": link.language,
                "quality": link.quality,
                "sponsored": link.is_sponsored,
            }
            for link in links
        ]

    def get_seasons(self, obj):
        if obj.kind != Content.Kind.SERIES:
            return []
        return [
            {
                "number": season.number,
                "title": season.title,
                "episodes": [
                    {
                        "number": episode.number,
                        "title": episode.title,
                        "release_date": episode.release_date,
                    }
                    for episode in season.episodes.all()
                ],
            }
            for season in obj.seasons.prefetch_related("episodes").all()
        ]


class GenreSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = Genre
        fields = ("slug", "name")

    def get_name(self, obj):
        locale = self.context.get("locale", "en")
        translations = list(obj.translations.all())
        translation = next(
            (item for item in translations if item.language == locale),
            next((item for item in translations if item.language == "en"), None),
        )
        return translation.name if translation else obj.slug


class PartnerLinkSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PartnerLink
        fields = ("id", "site", "content", "destination_url", "language", "quality")
        read_only_fields = ("id",)

    def validate_site(self, site):
        user = self.context["request"].user
        from .models import Partner

        if not Partner.objects.filter(owner=user, sites=site).exists():
            raise serializers.ValidationError(
                "You can submit links only for your own partner site."
            )
        if not site.is_verified or not site.is_active:
            raise serializers.ValidationError(
                "Only active, verified websites can submit links."
            )
        if not site.partner.is_approved:
            raise serializers.ValidationError("The partner account is not approved.")
        active_subscription = (
            PartnerSubscription.objects.filter(
                partner=site.partner,
                status=PartnerSubscription.Status.ACTIVE,
                starts_at__lte=timezone.now(),
                ends_at__gt=timezone.now(),
            )
            .select_related("plan")
            .order_by("-ends_at")
            .first()
        )
        if active_subscription is None:
            raise serializers.ValidationError(
                "An active subscription is required to submit viewing links."
            )
        active_links = PartnerLink.objects.filter(
            site__partner=site.partner,
            status__in=(PartnerLink.Status.PENDING, PartnerLink.Status.APPROVED),
            is_active=True,
        ).count()
        if active_links >= active_subscription.plan.active_link_limit:
            raise serializers.ValidationError(
                "The active link limit for your subscription has been reached."
            )
        return site

    def validate_destination_url(self, value):
        from urllib.parse import urlparse

        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.hostname:
            raise serializers.ValidationError(
                "Viewing links must use a secure HTTPS URL."
            )
        return value

    def validate(self, attrs):
        from urllib.parse import urlparse

        destination_host = (urlparse(attrs["destination_url"]).hostname or "").lower()
        site_host = (urlparse(attrs["site"].url).hostname or "").lower()
        if destination_host != site_host and not destination_host.endswith(
            f".{site_host}"
        ):
            raise serializers.ValidationError(
                {
                    "destination_url": (
                        "Viewing links must stay on the verified partner website "
                        "or one of its subdomains."
                    )
                }
            )
        return attrs

    def create(self, validated_data):
        return PartnerLink.objects.create(
            **validated_data, status=PartnerLink.Status.PENDING
        )


class RegistrationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_email(self, value):
        email = value.strip().lower()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        user_model = get_user_model()
        email = validated_data["email"]
        return user_model.objects.create_user(
            username=email,
            email=email,
            password=validated_data["password"],
        )


class PartnerRegistrationSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=180)

    def create(self, validated_data):
        return Partner.objects.create(
            owner=self.context["request"].user,
            name=validated_data["name"].strip(),
        )


class PartnerSiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PartnerSite
        fields = ("id", "name", "url", "is_verified", "is_active", "created_at")
        read_only_fields = ("id", "is_verified", "is_active", "created_at")

    def validate_url(self, value):
        from urllib.parse import urlparse

        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.hostname:
            raise serializers.ValidationError("Partner websites must use HTTPS.")
        return value

    def create(self, validated_data):
        partner = Partner.objects.filter(owner=self.context["request"].user).first()
        if partner is None:
            raise serializers.ValidationError(
                "Register a partner account before adding a website."
            )
        return PartnerSite.objects.create(partner=partner, **validated_data)


class FavoriteSerializer(serializers.ModelSerializer):
    content = ContentListSerializer(read_only=True)
    content_slug = serializers.SlugField(write_only=True)

    class Meta:
        model = Favorite
        fields = ("id", "content", "content_slug", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_content_slug(self, value):
        try:
            return Content.objects.get(slug=value, status=Content.Status.PUBLISHED)
        except Content.DoesNotExist as exc:
            raise serializers.ValidationError("Published content was not found.") from exc

    def create(self, validated_data):
        favorite, _ = Favorite.objects.get_or_create(
            user=self.context["request"].user,
            content=validated_data["content_slug"],
        )
        return favorite


class WatchlistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Watchlist
        fields = ("id", "name", "created_at")
        read_only_fields = ("id", "created_at")


class WatchlistItemSerializer(serializers.ModelSerializer):
    content = ContentListSerializer(read_only=True)
    content_slug = serializers.SlugField(write_only=True)

    class Meta:
        model = WatchlistItem
        fields = ("id", "content", "content_slug", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_content_slug(self, value):
        try:
            return Content.objects.get(slug=value, status=Content.Status.PUBLISHED)
        except Content.DoesNotExist as exc:
            raise serializers.ValidationError("Published content was not found.") from exc

    def create(self, validated_data):
        item, _ = WatchlistItem.objects.get_or_create(
            watchlist=self.context["watchlist"],
            content=validated_data["content_slug"],
        )
        return item


def validate_locale(value):
    if value not in SUPPORTED_LOCALE_CODES:
        raise serializers.ValidationError(
            f"Unsupported locale. Choose one of: {', '.join(sorted(SUPPORTED_LOCALE_CODES))}."
        )
    return value
