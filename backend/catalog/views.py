from django.contrib.auth import authenticate, get_user_model, login, logout
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404
from django.middleware.csrf import get_token
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Content,
    ContentTranslation,
    Favorite,
    Genre,
    Partner,
    PartnerLink,
    PartnerSite,
    SUPPORTED_LANGUAGES,
    UserRating,
    Watchlist,
    WatchlistItem,
)
from .serializers import (
    ContentDetailSerializer,
    ContentListSerializer,
    FavoriteSerializer,
    GenreSerializer,
    PartnerRegistrationSerializer,
    PartnerSiteSerializer,
    PartnerLinkSubmissionSerializer,
    RegistrationSerializer,
    WatchlistItemSerializer,
    WatchlistSerializer,
    validate_locale,
)


def requested_locale(request):
    return validate_locale(request.query_params.get("locale", "en"))


def published_contents():
    return (
        Content.objects.filter(status=Content.Status.PUBLISHED)
        .prefetch_related(
            Prefetch(
                "translations",
                queryset=ContentTranslation.objects.order_by("language"),
            ),
            "genres__translations",
            "trailers",
            "seasons__episodes",
        )
        .distinct()
    )


class LocaleListView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response(
            [{"code": code, "name": name} for code, name in SUPPORTED_LANGUAGES]
        )


class CsrfView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response({"csrfToken": get_token(request._request)})


class RegistrationView(APIView):
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        login(request._request, user)
        return Response(
            {"id": user.pk, "email": user.email}, status=status.HTTP_201_CREATED
        )


class LoginView(APIView):
    throttle_scope = "auth"

    def post(self, request):
        email = str(request.data.get("email", "")).strip().lower()
        password = request.data.get("password", "")
        user = authenticate(request._request, username=email, password=password)
        if user is None:
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        login(request._request, user)
        return Response({"id": user.pk, "email": user.email})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CurrentUserView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated()]

    def get(self, request):
        if not request.user.is_authenticated:
            return Response({"authenticated": False})
        return Response(
            {
                "authenticated": True,
                "id": request.user.pk,
                "email": request.user.email,
            }
        )

    def delete(self, request):
        user = get_user_model().objects.get(pk=request.user.pk)
        user.is_active = False
        user.save(update_fields=("is_active",))
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class FavoriteListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        favorites = (
            Favorite.objects.filter(user=request.user)
            .select_related("content")
            .prefetch_related(
                "content__translations",
                "content__genres__translations",
            )
        )
        locale = requested_locale(request)
        serializer = ContentListSerializer(
            [favorite.content for favorite in favorites],
            many=True,
            context={"request": request, "locale": locale},
        )
        return Response(serializer.data)

    def post(self, request):
        serializer = FavoriteSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        favorite = serializer.save()
        return Response({"id": favorite.id}, status=status.HTTP_201_CREATED)

    def delete(self, request):
        slug = request.query_params.get("slug", "")
        Favorite.objects.filter(
            user=request.user, content__slug=slug
        ).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RatingView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, slug):
        score = request.data.get("score")
        try:
            score = int(score)
            if score < 1 or score > 10:
                raise ValueError
        except (TypeError, ValueError) as exc:
            raise ValidationError({"score": "Rating must be a whole number from 1 to 10."}) from exc
        content = get_object_or_404(
            Content, slug=slug, status=Content.Status.PUBLISHED
        )
        rating, _ = UserRating.objects.update_or_create(
            user=request.user,
            content=content,
            defaults={"score": score},
        )
        return Response({"score": rating.score})


class WatchlistView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        lists = Watchlist.objects.filter(user=request.user).prefetch_related(
            "items__content__translations", "items__content__genres__translations"
        )
        locale = requested_locale(request)
        return Response(
            [
                {
                    "id": watchlist.id,
                    "name": watchlist.name,
                    "items": ContentListSerializer(
                        [item.content for item in watchlist.items.all()],
                        many=True,
                        context={"request": request, "locale": locale},
                    ).data,
                }
                for watchlist in lists
            ]
        )

    def post(self, request):
        serializer = WatchlistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        watchlist = serializer.save(user=request.user)
        return Response({"id": watchlist.id, "name": watchlist.name}, status=201)


class WatchlistItemsView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, watchlist_id):
        watchlist = get_object_or_404(Watchlist, pk=watchlist_id, user=request.user)
        serializer = WatchlistItemSerializer(
            data=request.data,
            context={"request": request, "watchlist": watchlist},
        )
        serializer.is_valid(raise_exception=True)
        item = serializer.save()
        return Response({"id": item.id}, status=201)

    def delete(self, request, watchlist_id):
        slug = request.query_params.get("slug", "")
        WatchlistItem.objects.filter(
            watchlist_id=watchlist_id,
            watchlist__user=request.user,
            content__slug=slug,
        ).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ContentListView(generics.ListAPIView):
    serializer_class = ContentListSerializer
    authentication_classes = []
    permission_classes = []

    def get_queryset(self):
        request = self.request
        queryset = published_contents()
        kind = request.query_params.get("type")
        if kind:
            valid_kinds = {choice[0] for choice in Content.Kind.choices}
            if kind not in valid_kinds:
                raise ValidationError({"type": "Unsupported content type."})
            queryset = queryset.filter(kind=kind)

        query = request.query_params.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(original_title__icontains=query)
                | Q(translations__title__icontains=query)
                | Q(alternate_titles__icontains=query)
            )

        genre = request.query_params.get("genre")
        if genre:
            queryset = queryset.filter(genres__slug=genre, genres__is_active=True)

        year = request.query_params.get("year")
        if year:
            try:
                year = int(year)
                if year < 1888 or year > 2200:
                    raise ValueError
            except ValueError as exc:
                raise ValidationError({"year": "Enter a valid release year."}) from exc
            queryset = queryset.filter(release_date__year=year)

        if request.query_params.get("featured") == "true":
            queryset = queryset.filter(is_featured=True)
        if request.query_params.get("premieres") == "true":
            from django.utils import timezone

            queryset = queryset.filter(release_date__gte=timezone.localdate())

        ordering = request.query_params.get("sort", "newest")
        orderings = {
            "newest": ("-release_date", "original_title"),
            "oldest": ("release_date", "original_title"),
            "rating": ("-rating", "-release_date"),
            "title": ("original_title",),
        }
        if ordering not in orderings:
            raise ValidationError({"sort": "Unsupported sort order."})
        return queryset.order_by(*orderings[ordering])

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["locale"] = requested_locale(self.request)
        return context


class ContentDetailView(generics.RetrieveAPIView):
    serializer_class = ContentDetailSerializer
    authentication_classes = []
    permission_classes = []
    lookup_field = "slug"

    def get_queryset(self):
        return published_contents()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["locale"] = requested_locale(self.request)
        return context


class GenreListView(generics.ListAPIView):
    serializer_class = GenreSerializer
    authentication_classes = []
    permission_classes = []
    pagination_class = None

    def get_queryset(self):
        return Genre.objects.filter(is_active=True).prefetch_related("translations")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["locale"] = requested_locale(self.request)
        return context


class PartnerLinkSubmissionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PartnerLinkSubmissionSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        link = serializer.save()
        return Response(
            {"id": link.id, "status": link.status}, status=201
        )

    def get(self, request):
        links = (
            PartnerLink.objects.filter(site__partner__owner=request.user)
            .select_related("site", "content")
            .order_by("-created_at")
        )
        return Response(
            [
                {
                    "id": link.id,
                    "site": link.site.name,
                    "content": link.content.original_title,
                    "status": link.status,
                    "rejection_reason": link.rejection_reason,
                    "created_at": link.created_at,
                }
                for link in links
            ]
        )


class MyPartnerView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        partners = Partner.objects.filter(owner=request.user).prefetch_related(
            "sites", "subscriptions__plan"
        )
        return Response(
            [
                {
                    "id": partner.id,
                    "name": partner.name,
                    "is_approved": partner.is_approved,
                    "active_links": PartnerLink.objects.filter(
                        site__partner=partner,
                        status=PartnerLink.Status.APPROVED,
                        is_active=True,
                    ).count(),
                    "pending_links": PartnerLink.objects.filter(
                        site__partner=partner, status=PartnerLink.Status.PENDING
                    ).count(),
                    "subscriptions": [
                        {
                            "plan": subscription.plan.name,
                            "status": subscription.status,
                            "ends_at": subscription.ends_at,
                        }
                        for subscription in partner.subscriptions.all()
                    ],
                    "sites": [
                        {
                            "id": site.id,
                            "name": site.name,
                            "url": site.url,
                            "is_verified": site.is_verified,
                            "is_active": site.is_active,
                        }
                        for site in partner.sites.all()
                    ],
                }
                for partner in partners
            ]
        )

    def post(self, request):
        if Partner.objects.filter(owner=request.user).exists():
            return Response(
                {"detail": "A partner account already exists."},
                status=status.HTTP_409_CONFLICT,
            )
        serializer = PartnerRegistrationSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        partner = serializer.save()
        return Response(
            {"id": partner.id, "name": partner.name, "is_approved": False},
            status=status.HTTP_201_CREATED,
        )


class PartnerSiteListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        sites = PartnerSite.objects.filter(
            partner__owner=request.user
        ).order_by("name")
        return Response(PartnerSiteSerializer(sites, many=True).data)

    def post(self, request):
        serializer = PartnerSiteSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        site = serializer.save()
        return Response(
            PartnerSiteSerializer(site).data, status=status.HTTP_201_CREATED
        )
