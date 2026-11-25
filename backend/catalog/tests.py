from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework.test import APIRequestFactory

from .models import (
    Content,
    ContentTranslation,
    Genre,
    GenreTranslation,
    Partner,
    PartnerLink,
    PartnerPlan,
    PartnerSite,
    PartnerSubscription,
    Season,
    Episode,
    Trailer,
)
from .serializers import PartnerLinkSubmissionSerializer


class AdminBrandingTests(TestCase):
    def test_admin_login_uses_moviscope_branding(self):
        response = self.client.get(reverse("admin:login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "MOVISCOPE")
        self.assertContains(response, "admin/css/moviscope-admin.css")


class CatalogApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.genre = Genre.objects.create(slug="science-fiction")
        GenreTranslation.objects.create(
            genre=self.genre, language="en", name="Science fiction"
        )
        self.content = Content.objects.create(
            slug="sample-film",
            kind=Content.Kind.MOVIE,
            original_title="Sample Film",
            status=Content.Status.PUBLISHED,
        )
        ContentTranslation.objects.create(
            content=self.content,
            language="uz",
            title="Namunaviy film",
            synopsis="O'zbekcha tavsif.",
        )
        self.content.genres.add(self.genre)

    def test_list_returns_translation_and_original_title(self):
        response = self.client.get(reverse("content-list"), {"locale": "uz"})

        self.assertEqual(response.status_code, 200)
        result = response.json()["results"][0]
        self.assertEqual(result["title"], "Namunaviy film")
        self.assertEqual(result["original_title"], "Sample Film")
        self.assertEqual(result["locale_used"], "uz")

    def test_missing_translation_is_explicitly_reported_as_original(self):
        response = self.client.get(reverse("content-list"), {"locale": "fr"})

        self.assertEqual(response.status_code, 200)
        result = response.json()["results"][0]
        self.assertEqual(result["title"], "Sample Film")
        self.assertEqual(result["locale_used"], "original")

    def test_catalog_supports_search_type_and_genre_filters(self):
        response = self.client.get(
            reverse("content-list"),
            {"q": "sample", "type": "movie", "genre": "science-fiction"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)

    def test_unpublished_content_is_not_public(self):
        Content.objects.create(
            slug="draft-film",
            kind=Content.Kind.MOVIE,
            original_title="Draft Film",
            status=Content.Status.DRAFT,
        )

        response = self.client.get(reverse("content-list"))

        self.assertEqual(response.json()["count"], 1)

    def test_bad_filter_and_locale_return_validation_errors(self):
        response = self.client.get(reverse("content-list"), {"type": "unknown"})
        self.assertEqual(response.status_code, 400)
        response = self.client.get(reverse("content-list"), {"locale": "xx"})
        self.assertEqual(response.status_code, 400)

    def test_non_youtube_trailer_is_rejected(self):
        trailer = Trailer(content=self.content, url="https://example.com/trailer")
        with self.assertRaises(Exception):
            trailer.full_clean()

    def test_detail_embeds_only_valid_official_youtube_trailers(self):
        Trailer.objects.create(
            content=self.content,
            url="https://www.youtube.com/watch?v=abcdefghijk",
            is_official=True,
        )
        Trailer.objects.create(
            content=self.content,
            url="https://youtu.be/abcdefghijk",
            is_official=False,
        )

        response = self.client.get(
            reverse("content-detail", args=("sample-film",))
        )

        self.assertEqual(len(response.json()["trailers"]), 1)
        self.assertEqual(
            response.json()["trailers"][0]["embed_url"],
            "https://www.youtube-nocookie.com/embed/abcdefghijk",
        )

    def test_series_detail_contains_seasons_and_episodes(self):
        series = Content.objects.create(
            slug="sample-series",
            kind=Content.Kind.SERIES,
            original_title="Sample Series",
            status=Content.Status.PUBLISHED,
        )
        season = Season.objects.create(content=series, number=1, title="Season 1")
        Episode.objects.create(season=season, number=1, title="Pilot")

        response = self.client.get(reverse("content-detail", args=("sample-series",)))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["seasons"][0]["episodes"][0]["title"], "Pilot")

    def test_partner_link_requires_https(self):
        user = get_user_model().objects.create_user(
            username="partner", password="StrongPassword123"
        )
        partner = Partner.objects.create(owner=user, name="Verified partner", is_approved=True)
        site = PartnerSite.objects.create(
            partner=partner,
            name="Watch legally",
            url="https://watch.example",
            is_verified=True,
        )
        link = PartnerLink(
            site=site,
            content=self.content,
            destination_url="http://watch.example/title",
            language="en",
        )
        with self.assertRaises(Exception):
            link.full_clean()

    def test_partner_submission_cannot_link_off_verified_site(self):
        user = get_user_model().objects.create_user(
            username="partner", password="StrongPassword123"
        )
        partner = Partner.objects.create(owner=user, name="Verified partner", is_approved=True)
        site = PartnerSite.objects.create(
            partner=partner,
            name="Watch legally",
            url="https://watch.example",
            is_verified=True,
        )
        plan = PartnerPlan.objects.create(name="BUSINESS", monthly_price=249000)
        PartnerSubscription.objects.create(
            partner=partner,
            plan=plan,
            status=PartnerSubscription.Status.ACTIVE,
            starts_at=timezone.now() - timedelta(minutes=1),
            ends_at=timezone.now() + timedelta(days=30),
        )
        request = APIRequestFactory().post("/api/v1/partner/links/")
        request.user = user
        serializer = PartnerLinkSubmissionSerializer(
            data={
                "site": site.id,
                "content": self.content.id,
                "destination_url": "https://unrelated.example/title",
                "language": "en",
                "quality": "HD",
            },
            context={"request": request},
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("destination_url", serializer.errors)

    def test_public_detail_hides_unpaid_or_unverified_partner_links(self):
        user = get_user_model().objects.create_user(
            username="partner", password="StrongPassword123"
        )
        partner = Partner.objects.create(owner=user, name="Partner", is_approved=True)
        site = PartnerSite.objects.create(
            partner=partner,
            name="Watch legally",
            url="https://watch.example",
            is_verified=True,
        )
        link = PartnerLink.objects.create(
            site=site,
            content=self.content,
            destination_url="https://watch.example/title",
            language="en",
            status=PartnerLink.Status.APPROVED,
        )

        response = self.client.get(reverse("content-detail", args=("sample-film",)))
        self.assertEqual(response.json()["viewing_options"], [])

        plan = PartnerPlan.objects.create(name="START", monthly_price=99000)
        PartnerSubscription.objects.create(
            partner=partner,
            plan=plan,
            status=PartnerSubscription.Status.ACTIVE,
            starts_at=timezone.now(),
            ends_at=timezone.now() + timedelta(days=30),
        )
        response = self.client.get(reverse("content-detail", args=("sample-film",)))
        self.assertEqual(len(response.json()["viewing_options"]), 1)
        self.assertEqual(response.json()["viewing_options"][0]["destination_url"], link.destination_url)

    def test_partner_link_submission_requires_authentication(self):
        response = self.client.post(reverse("partner-links"), {}, format="json")
        self.assertEqual(response.status_code, 403)


class AccountApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Content.objects.create(
            slug="sample-film",
            kind=Content.Kind.MOVIE,
            original_title="Sample Film",
            status=Content.Status.PUBLISHED,
        )

    def test_registration_hashes_password_and_creates_session(self):
        response = self.client.post(
            reverse("auth-register"),
            {"email": "visitor@example.com", "password": "Long-Unique-Passphrase-981"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        user = get_user_model().objects.get(email="visitor@example.com")
        self.assertNotEqual(user.password, "Long-Unique-Passphrase-981")
        self.assertTrue(user.password.startswith("argon2$"))
        self.assertTrue(user.check_password("Long-Unique-Passphrase-981"))
        self.assertEqual(
            self.client.get(reverse("auth-me")).status_code,
            200,
        )

    def test_duplicate_email_is_rejected(self):
        get_user_model().objects.create_user(
            username="visitor@example.com",
            email="visitor@example.com",
            password="Long-Unique-Passphrase-981",
        )
        response = self.client.post(
            reverse("auth-register"),
            {"email": "VISITOR@example.com", "password": "Other-Unique-Passphrase-321"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_current_user_endpoint_reports_anonymous_session_without_error(self):
        response = self.client.get(reverse("auth-me"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"authenticated": False})

    def test_registration_requires_csrf_token(self):
        client = APIClient(enforce_csrf_checks=True)
        csrf_response = client.get(reverse("auth-csrf"))
        csrf_token = csrf_response.json()["csrfToken"]
        response = client.post(
            reverse("auth-register"),
            {"email": "secure@example.com", "password": "Long-Unique-Passphrase-981"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

        response = client.post(
            reverse("auth-register"),
            {"email": "secure@example.com", "password": "Long-Unique-Passphrase-981"},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        self.assertEqual(response.status_code, 201)

    def test_favorite_requires_login_and_is_idempotent(self):
        response = self.client.post(
            reverse("favorites"), {"content_slug": "sample-film"}, format="json"
        )
        self.assertEqual(response.status_code, 403)

        user = get_user_model().objects.create_user(
            username="visitor", password="Long-Unique-Passphrase-981"
        )
        self.client.force_authenticate(user=user)
        for _ in range(2):
            response = self.client.post(
                reverse("favorites"), {"content_slug": "sample-film"}, format="json"
            )
            self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(user.favorites.count(), 1)
