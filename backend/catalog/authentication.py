from rest_framework.authentication import SessionAuthentication


class CsrfSessionAuthentication(SessionAuthentication):
    def authenticate(self, request):
        user = getattr(request._request, "user", None)
        if user is not None and not user.is_active:
            user = None
        self.enforce_csrf(request)
        if user is None:
            return None
        return user, None
