from django.contrib import admin

from .models import (
    Content,
    ContentTranslation,
    Episode,
    Favorite,
    Genre,
    GenreTranslation,
    Partner,
    PartnerLink,
    PartnerLinkClick,
    PartnerPlan,
    PartnerSite,
    PartnerSubscription,
    Season,
    Trailer,
    UserRating,
    Watchlist,
    WatchlistItem,
)

admin.site.site_header = "MOVISCOPE administration"
admin.site.site_title = "MOVISCOPE Admin"
admin.site.index_title = "MOVISCOPE control panel"


class ContentTranslationInline(admin.TabularInline):
    model = ContentTranslation
    extra = 1


class TrailerInline(admin.TabularInline):
    model = Trailer
    extra = 0


class SeasonInline(admin.TabularInline):
    model = Season
    extra = 0


@admin.register(Content)
class ContentAdmin(admin.ModelAdmin):
    list_display = (
        "original_title",
        "kind",
        "status",
        "release_date",
        "is_featured",
        "is_demo",
    )
    list_filter = ("kind", "status", "is_featured", "is_demo", "country_code")
    search_fields = ("original_title", "slug", "translations__title")
    prepopulated_fields = {"slug": ("original_title",)}
    filter_horizontal = ("genres",)
    inlines = (ContentTranslationInline, TrailerInline, SeasonInline)


class GenreTranslationInline(admin.TabularInline):
    model = GenreTranslation
    extra = 1


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("slug", "is_active")
    inlines = (GenreTranslationInline,)


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "is_approved", "created_at")
    list_filter = ("is_approved",)
    search_fields = ("name", "owner__email", "owner__username")


@admin.register(PartnerSite)
class PartnerSiteAdmin(admin.ModelAdmin):
    list_display = ("name", "partner", "is_verified", "is_active")
    list_filter = ("is_verified", "is_active")
    search_fields = ("name", "url", "partner__name")


@admin.register(PartnerLink)
class PartnerLinkAdmin(admin.ModelAdmin):
    list_display = ("content", "site", "language", "quality", "status", "is_sponsored")
    list_filter = ("status", "language", "is_sponsored")
    search_fields = ("content__original_title", "site__name", "destination_url")
    readonly_fields = ("created_at",)


@admin.register(PartnerLinkClick)
class PartnerLinkClickAdmin(admin.ModelAdmin):
    list_display = ("link", "country_code", "created_at")
    readonly_fields = ("link", "country_code", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


admin.site.register(PartnerPlan)
admin.site.register(PartnerSubscription)
admin.site.register(Season)
admin.site.register(Episode)
admin.site.register(Favorite)
admin.site.register(UserRating)
admin.site.register(Watchlist)
admin.site.register(WatchlistItem)
