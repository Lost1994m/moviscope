from django.urls import path

from .views import (
    ContentDetailView,
    ContentListView,
    CsrfView,
    CurrentUserView,
    FavoriteListView,
    GenreListView,
    LoginView,
    LogoutView,
    LocaleListView,
    MyPartnerView,
    PartnerSiteListView,
    PartnerLinkSubmissionView,
    RatingView,
    RegistrationView,
    WatchlistItemsView,
    WatchlistView,
)

urlpatterns = [
    path("locales/", LocaleListView.as_view(), name="locales"),
    path("auth/csrf/", CsrfView.as_view(), name="auth-csrf"),
    path("auth/register/", RegistrationView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", CurrentUserView.as_view(), name="auth-me"),
    path("contents/", ContentListView.as_view(), name="content-list"),
    path("contents/<slug:slug>/", ContentDetailView.as_view(), name="content-detail"),
    path("genres/", GenreListView.as_view(), name="genre-list"),
    path("favorites/", FavoriteListView.as_view(), name="favorites"),
    path("ratings/<slug:slug>/", RatingView.as_view(), name="content-rating"),
    path("watchlists/", WatchlistView.as_view(), name="watchlists"),
    path(
        "watchlists/<int:watchlist_id>/items/",
        WatchlistItemsView.as_view(),
        name="watchlist-items",
    ),
    path("partner/me/", MyPartnerView.as_view(), name="partner-me"),
    path("partner/sites/", PartnerSiteListView.as_view(), name="partner-sites"),
    path("partner/links/", PartnerLinkSubmissionView.as_view(), name="partner-links"),
]
