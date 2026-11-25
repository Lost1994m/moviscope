import re
from urllib.parse import parse_qs, urlparse

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


SUPPORTED_LANGUAGES = (
    ("en", "English"),
    ("uz", "O'zbekcha"),
    ("ru", "Русский"),
    ("tr", "Türkçe"),
    ("ar", "العربية"),
    ("es", "Español"),
    ("fr", "Français"),
    ("de", "Deutsch"),
    ("zh", "中文"),
    ("hi", "हिन्दी"),
)


class Genre(models.Model):
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.slug


class GenreTranslation(models.Model):
    genre = models.ForeignKey(
        Genre, related_name="translations", on_delete=models.CASCADE
    )
    language = models.CharField(max_length=2, choices=SUPPORTED_LANGUAGES)
    name = models.CharField(max_length=80)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("genre", "language"), name="unique_genre_translation"
            )
        ]
        ordering = ("name",)

    def __str__(self):
        return f"{self.name} ({self.language})"


class Content(models.Model):
    class Kind(models.TextChoices):
        MOVIE = "movie", "Movie"
        SERIES = "series", "Series"
        ANIME = "anime", "Anime"
        ANIMATION = "animation", "Animation"
        DOCUMENTARY = "documentary", "Documentary"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    slug = models.SlugField(unique=True)
    kind = models.CharField(max_length=16, choices=Kind.choices, db_index=True)
    original_title = models.CharField(max_length=240)
    alternate_titles = models.JSONField(default=list, blank=True)
    release_date = models.DateField(null=True, blank=True, db_index=True)
    country_code = models.CharField(max_length=2, blank=True)
    duration_minutes = models.PositiveSmallIntegerField(null=True, blank=True)
    age_rating = models.CharField(max_length=20, blank=True)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )
    poster_url = models.URLField(max_length=500, blank=True)
    backdrop_url = models.URLField(max_length=500, blank=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.DRAFT, db_index=True
    )
    is_demo = models.BooleanField(default=False, db_index=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    genres = models.ManyToManyField(Genre, related_name="contents", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-release_date", "original_title")
        indexes = [
            models.Index(fields=("status", "kind", "release_date")),
            models.Index(fields=("status", "is_featured")),
        ]

    def __str__(self):
        return self.original_title


class ContentTranslation(models.Model):
    content = models.ForeignKey(
        Content, related_name="translations", on_delete=models.CASCADE
    )
    language = models.CharField(max_length=2, choices=SUPPORTED_LANGUAGES)
    title = models.CharField(max_length=240)
    synopsis = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("content", "language"), name="unique_content_translation"
            )
        ]
        ordering = ("language",)

    def __str__(self):
        return f"{self.title} ({self.language})"


def validate_official_trailer(value):
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    valid_hosts = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
    if parsed.scheme != "https" or host not in valid_hosts:
        raise ValidationError("Trailers must link to an official YouTube source.")
    if host == "youtu.be":
        video_id = parsed.path.strip("/")
    else:
        video_id = parse_qs(parsed.query).get("v", [""])[0]
        if not video_id and parsed.path.startswith("/embed/"):
            video_id = parsed.path.split("/")[2]
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValidationError("Enter a valid YouTube video URL.")


class Trailer(models.Model):
    content = models.ForeignKey(
        Content, related_name="trailers", on_delete=models.CASCADE
    )
    url = models.URLField(max_length=500, validators=[validate_official_trailer])
    is_official = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("-is_official", "id")

    @property
    def youtube_id(self):
        parsed = urlparse(self.url)
        if parsed.hostname == "youtu.be":
            return parsed.path.strip("/")
        if parsed.path.startswith("/embed/"):
            return parsed.path.split("/")[2]
        return parse_qs(parsed.query).get("v", [""])[0]

    def __str__(self):
        return f"Trailer: {self.content}"


class Season(models.Model):
    content = models.ForeignKey(
        Content, related_name="seasons", on_delete=models.CASCADE
    )
    number = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=240, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("content", "number"), name="unique_content_season"
            )
        ]
        ordering = ("number",)

    def __str__(self):
        return f"{self.content} - Season {self.number}"


class Episode(models.Model):
    season = models.ForeignKey(
        Season, related_name="episodes", on_delete=models.CASCADE
    )
    number = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=240)
    release_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("season", "number"), name="unique_season_episode"
            )
        ]
        ordering = ("number",)

    def __str__(self):
        return f"{self.season} - Episode {self.number}"


class Partner(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="owned_partners", on_delete=models.PROTECT
    )
    name = models.CharField(max_length=180)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class PartnerSite(models.Model):
    partner = models.ForeignKey(
        Partner, related_name="sites", on_delete=models.PROTECT
    )
    name = models.CharField(max_length=180)
    url = models.URLField(max_length=500)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class PartnerPlan(models.Model):
    name = models.CharField(max_length=80, unique=True)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="UZS")
    active_link_limit = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class PartnerSubscription(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACTIVE = "active", "Active"
        EXPIRED = "expired", "Expired"
        CANCELLED = "cancelled", "Cancelled"

    partner = models.ForeignKey(
        Partner, related_name="subscriptions", on_delete=models.PROTECT
    )
    plan = models.ForeignKey(
        PartnerPlan, related_name="subscriptions", on_delete=models.PROTECT
    )
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_current(self):
        now = timezone.now()
        return (
            self.status == self.Status.ACTIVE
            and self.starts_at is not None
            and self.starts_at <= now
            and self.ends_at is not None
            and self.ends_at > now
        )

    def __str__(self):
        return f"{self.partner}: {self.plan}"


class PartnerLink(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        SUSPENDED = "suspended", "Suspended"

    site = models.ForeignKey(
        PartnerSite, related_name="links", on_delete=models.PROTECT
    )
    content = models.ForeignKey(
        Content, related_name="partner_links", on_delete=models.PROTECT
    )
    destination_url = models.URLField(max_length=1000)
    language = models.CharField(max_length=2, choices=SUPPORTED_LANGUAGES)
    quality = models.CharField(max_length=20, blank=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    rejection_reason = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    is_sponsored = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=("content", "status", "is_active"))]

    def clean(self):
        parsed = urlparse(self.destination_url)
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValidationError(
                {"destination_url": "Viewing links must use a secure HTTPS URL."}
            )

    def __str__(self):
        return f"{self.site.name} - {self.content}"


class PartnerLinkClick(models.Model):
    link = models.ForeignKey(
        PartnerLink, related_name="clicks", on_delete=models.PROTECT
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    country_code = models.CharField(max_length=2, blank=True)

    def __str__(self):
        return f"Click {self.link_id} at {self.created_at}"


class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="favorites", on_delete=models.CASCADE
    )
    content = models.ForeignKey(
        Content, related_name="favorited_by", on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("user", "content"), name="unique_user_favorite"
            )
        ]
        ordering = ("-created_at",)


class UserRating(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="content_ratings", on_delete=models.CASCADE
    )
    content = models.ForeignKey(
        Content, related_name="user_ratings", on_delete=models.CASCADE
    )
    score = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("user", "content"), name="unique_user_content_rating"
            )
        ]


class Watchlist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="watchlists", on_delete=models.CASCADE
    )
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("user", "name"), name="unique_user_watchlist_name"
            )
        ]


class WatchlistItem(models.Model):
    watchlist = models.ForeignKey(
        Watchlist, related_name="items", on_delete=models.CASCADE
    )
    content = models.ForeignKey(Content, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("watchlist", "content"), name="unique_watchlist_content"
            )
        ]
