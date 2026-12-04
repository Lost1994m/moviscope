import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from core.models import AdminBootstrapState


BOOTSTRAP_KEY = "initial-superuser-v1"
ENABLE_ENV = "DJANGO_BOOTSTRAP_ADMIN_ONCE"
RESET_ENABLE_ENV = "DJANGO_ADMIN_CREDENTIALS_ONCE"
RESET_KEY = "admin-credentials-once-v1"
USERNAME_ENV = "DJANGO_BOOTSTRAP_ADMIN_USERNAME"
EMAIL_ENV = "DJANGO_BOOTSTRAP_ADMIN_EMAIL"
PASSWORD_ENV = "DJANGO_BOOTSTRAP_ADMIN_PASSWORD"


class Command(BaseCommand):
    help = "Create the initial admin once, using credentials from environment variables."

    def handle(self, *args, **options):
        reset_credentials = os.environ.get(RESET_ENABLE_ENV) == "1"
        state_key = RESET_KEY if reset_credentials else BOOTSTRAP_KEY
        if AdminBootstrapState.objects.filter(pk=state_key).exists():
            self.stdout.write("Initial admin bootstrap already completed; skipping.")
            return

        if not reset_credentials and os.environ.get(ENABLE_ENV) != "1":
            self.stdout.write("Initial admin bootstrap is not enabled; skipping.")
            return

        username = os.environ.get(USERNAME_ENV, "").strip()
        if not username:
            raise CommandError(f"{USERNAME_ENV} must be configured.")

        user_model = get_user_model()
        username_field = user_model.USERNAME_FIELD
        email_field = user_model.get_email_field_name()
        user = user_model.objects.filter(**{username_field: username}).first()

        if reset_credentials:
            email = os.environ.get(EMAIL_ENV, "").strip()
            password = os.environ.get(PASSWORD_ENV)
            missing = [
                name
                for name, value in ((EMAIL_ENV, email), (PASSWORD_ENV, password))
                if not value
            ]
            if missing:
                raise CommandError(
                    "Configure the required credentials variable(s): "
                    + ", ".join(missing)
                )

        try:
            with transaction.atomic():
                if AdminBootstrapState.objects.filter(pk=state_key).exists():
                    self.stdout.write(
                        "Initial admin bootstrap already completed; skipping."
                    )
                    return

                if user is not None:
                    if not user.is_staff or not user.is_superuser:
                        raise CommandError(
                            "The configured username exists but is not a superuser."
                        )
                    if reset_credentials:
                        try:
                            validate_password(password, user=user)
                        except ValidationError as exc:
                            raise CommandError(
                                "The admin password does not meet Django's password policy."
                            ) from exc
                        user.set_password(password)
                        setattr(user, email_field, email)
                        user.save(update_fields=("password", email_field))
                else:
                    if not reset_credentials:
                        email = os.environ.get(EMAIL_ENV, "").strip()
                        password = os.environ.get(PASSWORD_ENV)
                    missing = [
                        name
                        for name, value in ((EMAIL_ENV, email), (PASSWORD_ENV, password))
                        if not value
                    ]
                    if missing:
                        raise CommandError(
                            "Configure the required bootstrap variable(s): "
                            + ", ".join(missing)
                        )

                    user_fields = {
                        username_field: username,
                        email_field: email,
                    }
                    candidate = user_model(**user_fields)
                    try:
                        validate_password(password, user=candidate)
                    except ValidationError as exc:
                        raise CommandError(
                            "The bootstrap password does not meet Django's password policy."
                        ) from exc

                    user_model.objects.create_superuser(
                        password=password,
                        **user_fields,
                    )

                AdminBootstrapState.objects.create(key=state_key)
        except IntegrityError as exc:
            if AdminBootstrapState.objects.filter(pk=state_key).exists():
                self.stdout.write(
                    "Initial admin bootstrap already completed; skipping."
                )
                return
            raise CommandError(
                "Could not complete the admin bootstrap because of a conflicting account."
            ) from exc

        if reset_credentials:
            self.stdout.write("Admin credentials configured once.")
        else:
            self.stdout.write("Initial admin bootstrap completed.")
