import pytest

from django.urls import reverse
from rest_registration.signers.register import RegisterSigner

from users.models import User


@pytest.mark.django_db
class TestRegistration:
    data = {
        "username": "new",
        "first_name": "New",
        "last_name": "User",
        "email": "new@test.com",
        "password": "A-new-pass-123",
        "password_confirm": "A-new-pass-123",
    }

    @pytest.fixture(autouse=True)
    def _setup(self, client):
        client.credentials()

    def test_email_is_unique(self, client):
        response = client.post(reverse("register"), {**self.data, "email": "USER1@test.com"})
        assert response.status_code == 400
        assert "email" in response.json()

    @pytest.mark.parametrize("username", ["User1", "USER1", "us\u0435r1", "\u0430lice"])
    def test_lookalike_username_is_refused(self, client, username):
        response = client.post(reverse("register"), {**self.data, "username": username})
        assert response.status_code == 400
        assert "username" in response.json()

    def test_link_works_once(self, client):
        assert client.post(reverse("register"), self.data).status_code == 201
        user = User.objects.get(username="new")
        assert not user.is_active
        link = RegisterSigner({"user_id": user.pk}, strict=False).get_signed_data()

        url = reverse("verify-registration")
        assert client.post(url, link).status_code == 200
        user.refresh_from_db()
        assert user.is_active and user.verified_date

        User.objects.filter(pk=user.pk).update(is_active=False)
        assert client.post(url, link).status_code == 400
        user.refresh_from_db()
        assert not user.is_active

        for user_id in (f" {user.pk}", f"{user.pk} ", f"\t{user.pk}", f"{user.pk}\n", f"0{user.pk}x"):
            padded = RegisterSigner({"user_id": user_id}, strict=False).get_signed_data()
            assert client.post(url, padded).status_code == 400
            user.refresh_from_db()
            assert not user.is_active

    def test_invalid_user_id(self, client):
        response = client.post(reverse("verify-registration"), {"user_id": "x", "timestamp": 1, "signature": "x"})
        assert response.status_code == 400
