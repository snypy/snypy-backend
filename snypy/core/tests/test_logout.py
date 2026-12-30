import pytest

from django.urls import reverse
from drf_multitokenauth.models import MultiToken


@pytest.mark.django_db
class TestLogout:
    url = reverse("auth-logout")

    def test_token_logout_deletes_the_token(self, client, initial_users):
        response = client.post(self.url)
        assert response.status_code == 200
        assert not MultiToken.objects.filter(pk=initial_users["token1"].pk).exists()

    def test_session_logout_ends_the_session(self, client, initial_users):
        client.credentials()
        client.force_login(initial_users["user1"])

        response = client.post(self.url)
        assert response.status_code == 200
        assert MultiToken.objects.filter(pk=initial_users["token1"].pk).exists()
        assert "_auth_user_id" not in client.session

    def test_logout_without_login(self, client):
        client.credentials()
        assert client.post(self.url).status_code == 401


@pytest.mark.django_db
class TestNoStore:
    def test_api_answers_are_not_stored(self, client):
        response = client.get(reverse("language-list"))
        assert response["Cache-Control"] == "no-store"

    def test_other_paths_are_unchanged(self, client):
        response = client.get("/admin/login/")
        assert response.get("Cache-Control") != "no-store"
