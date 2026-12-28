from datetime import timedelta

import pytest

from django.urls import reverse
from django.utils import timezone
from django_rest_passwordreset.models import ResetPasswordToken
from drf_multitokenauth.models import MultiToken


@pytest.mark.django_db
class TestTokens:
    url = reverse("user-current")

    @pytest.fixture(autouse=True)
    def _setup(self, initial_users):
        self.user1 = initial_users["user1"]
        self.user1.is_superuser = True
        self.user1.save()

    def age(self, days):
        MultiToken.objects.filter(user=self.user1).update(created=timezone.now() - timedelta(days=days))

    def test_expiry(self, client, settings):
        settings.AUTH_TOKEN_MAX_AGE_DAYS = 30
        self.age(29)
        assert client.get(self.url).status_code == 200
        self.age(31)
        assert client.get(self.url).status_code == 401
        assert not MultiToken.objects.filter(user=self.user1).exists()

    def test_expiry_disabled(self, client, settings):
        settings.AUTH_TOKEN_MAX_AGE_DAYS = 0
        self.age(5000)
        assert client.get(self.url).status_code == 200

    def test_password_reset_revokes_tokens(self, client):
        token = ResetPasswordToken.objects.create(user=self.user1)
        response = client.post(
            reverse("password_reset:reset-password-confirm"), {"token": token.key, "password": "A-new-pass-123"}
        )
        assert response.status_code == 200
        assert client.get(self.url).status_code == 401
        assert MultiToken.objects.exclude(user=self.user1).count() == 3

    def test_login_with_outdated_hash_keeps_tokens(self, client, settings):
        settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.ScryptPasswordHasher", *settings.PASSWORD_HASHERS]
        response = client.post(
            reverse("multi_token_auth:auth-login"), {"username": "user1", "password": "you_cannot_read_this"}
        )
        assert response.status_code == 200
        self.user1.refresh_from_db()
        assert self.user1.password.startswith("scrypt")
        assert client.get(self.url).status_code == 200
