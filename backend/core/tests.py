import os
import secrets
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command, CommandError
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from core.models import AdminBootstrapState


class HealthEndpointTests(TestCase):
    def test_health_endpoint_returns_ok(self):
        response = APIClient().get(reverse("health"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


class BootstrapSuperuserTests(TestCase):
    def bootstrap_environment(self, username, email, password):
        return {
            "DJANGO_BOOTSTRAP_ADMIN_ONCE": "1",
            "DJANGO_BOOTSTRAP_ADMIN_USERNAME": username,
            "DJANGO_BOOTSTRAP_ADMIN_EMAIL": email,
            "DJANGO_BOOTSTRAP_ADMIN_PASSWORD": password,
        }

    def test_bootstrap_is_opt_in(self):
        with patch.dict(os.environ, {}, clear=True):
            call_command("bootstrap_superuser")

        self.assertFalse(get_user_model().objects.filter(is_superuser=True).exists())
        self.assertFalse(AdminBootstrapState.objects.exists())

    def test_bootstrap_creates_superuser_once_and_skips_after_environment_is_removed(
        self,
    ):
        password = secrets.token_urlsafe(32)
        environment = self.bootstrap_environment(
            "initial-admin", "admin@example.invalid", password
        )

        with patch.dict(os.environ, environment, clear=True):
            call_command("bootstrap_superuser")

        user = get_user_model().objects.get(username="initial-admin")
        password_hash = user.password
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password(password))
        self.assertTrue(AdminBootstrapState.objects.exists())

        with patch.dict(os.environ, {}, clear=True):
            call_command("bootstrap_superuser")

        user.refresh_from_db()
        self.assertEqual(user.password, password_hash)

    def test_existing_superuser_is_marked_complete_without_resetting_password(self):
        old_password = secrets.token_urlsafe(32)
        get_user_model().objects.create_superuser(
            username="existing-admin",
            email="existing@example.invalid",
            password=old_password,
        )
        environment = {
            "DJANGO_BOOTSTRAP_ADMIN_ONCE": "1",
            "DJANGO_BOOTSTRAP_ADMIN_USERNAME": "existing-admin",
        }

        with patch.dict(os.environ, environment, clear=True):
            call_command("bootstrap_superuser")

        user = get_user_model().objects.get(username="existing-admin")
        self.assertTrue(user.check_password(old_password))
        self.assertTrue(AdminBootstrapState.objects.exists())

    def test_existing_non_superuser_is_not_promoted_automatically(self):
        get_user_model().objects.create_user(
            username="ordinary-user",
            email="ordinary@example.invalid",
            password=secrets.token_urlsafe(32),
        )
        environment = self.bootstrap_environment(
            "ordinary-user",
            "ordinary@example.invalid",
            secrets.token_urlsafe(32),
        )

        with patch.dict(os.environ, environment, clear=True):
            with self.assertRaises(CommandError):
                call_command("bootstrap_superuser")

        self.assertFalse(AdminBootstrapState.objects.exists())

    def test_credentials_once_resets_an_existing_superuser_only_once(self):
        user_model = get_user_model()
        AdminBootstrapState.objects.create(key="initial-superuser-v1")
        user_model.objects.create_superuser(
            username="existing-admin",
            email="old@example.invalid",
            password=secrets.token_urlsafe(32),
        )
        new_password = secrets.token_urlsafe(32)
        environment = {
            "DJANGO_ADMIN_CREDENTIALS_ONCE": "1",
            "DJANGO_BOOTSTRAP_ADMIN_USERNAME": "existing-admin",
            "DJANGO_BOOTSTRAP_ADMIN_EMAIL": "admin@example.invalid",
            "DJANGO_BOOTSTRAP_ADMIN_PASSWORD": new_password,
        }

        with patch.dict(os.environ, environment, clear=True):
            call_command("bootstrap_superuser")

        user = user_model.objects.get(username="existing-admin")
        self.assertTrue(user.check_password(new_password))
        self.assertEqual(user.email, "admin@example.invalid")
        self.assertTrue(
            AdminBootstrapState.objects.filter(pk="admin-credentials-once-v1").exists()
        )

        with patch.dict(os.environ, environment, clear=True):
            call_command("bootstrap_superuser")

        user.refresh_from_db()
        self.assertTrue(user.check_password(new_password))

    def test_credentials_once_rejects_non_superuser(self):
        get_user_model().objects.create_user(
            username="ordinary-user",
            email="ordinary@example.invalid",
            password=secrets.token_urlsafe(32),
        )
        environment = {
            "DJANGO_ADMIN_CREDENTIALS_ONCE": "1",
            "DJANGO_BOOTSTRAP_ADMIN_USERNAME": "ordinary-user",
            "DJANGO_BOOTSTRAP_ADMIN_EMAIL": "ordinary@example.invalid",
            "DJANGO_BOOTSTRAP_ADMIN_PASSWORD": secrets.token_urlsafe(32),
        }

        with patch.dict(os.environ, environment, clear=True):
            with self.assertRaises(CommandError):
                call_command("bootstrap_superuser")

        self.assertFalse(
            AdminBootstrapState.objects.filter(pk="admin-credentials-once-v1").exists()
        )
