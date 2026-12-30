import pytest

from django.contrib.auth.models import Permission
from django.urls import reverse

from drf_multitokenauth.models import MultiToken

from users.models import User


@pytest.mark.django_db
class TestUserApi:
    @pytest.fixture(autouse=True)
    def _setup(self, initial_users):
        self.user1 = initial_users["user1"]
        self.user2 = initial_users["user2"]
        self.root = User.objects.create_superuser("root", "root@test.com", "a-long-password")

    def grant(self, *codenames):
        self.user1.user_permissions.set(Permission.objects.filter(codename__in=codenames))

    def url(self, user):
        return reverse("user-detail", kwargs={"pk": user.pk})

    def test_addresses_of_others_are_hidden(self, client):
        self.grant("view_user")
        emails = {row["username"]: row["email"] for row in client.get(reverse("user-list")).json()}
        assert emails["user1"] == "user1@test.com"
        assert emails["user2"] == emails["root"] == ""
        assert client.get(reverse("user-current")).json()["email"] == "user1@test.com"

    def test_account_managers(self, client):
        self.grant("view_user", "add_user", "change_user", "delete_user")
        assert client.get(self.url(self.user2)).json()["email"] == "user2@test.com"
        assert client.patch(self.url(self.user2), {"email": "new@test.com"}).status_code == 200
        assert client.patch(self.url(self.root), {"email": "new@test.com"}).status_code == 403
        assert client.delete(self.url(self.root)).status_code == 403

    def test_is_staff_is_read_only(self, client):
        self.grant("view_user", "add_user", "change_user")
        client.patch(self.url(self.user1), {"is_staff": True})
        client.post(reverse("user-list"), {"username": "new", "is_staff": True})
        assert not User.objects.filter(username__in=["user1", "new"], is_staff=True).exists()

    def test_token_admin(self, client, initial_users):
        token = initial_users["token1"]
        client.credentials()
        client.force_login(self.root)
        url = reverse("admin:drf_multitokenauth_multitoken_changelist")
        response = client.get(url)
        assert response.status_code == 200
        assert token.key not in response.content.decode()
        detail = client.get(reverse("admin:drf_multitokenauth_multitoken_change", args=[token.pk]))
        assert detail.status_code == 403
        client.post(url, {"action": "revoke", "_selected_action": [token.pk]})
        assert not MultiToken.objects.filter(pk=token.pk).exists()

    def test_admin_deletes_user_with_token(self, client, initial_users):
        token = initial_users["token2"]
        client.credentials()
        client.force_login(self.root)
        url = reverse("admin:users_user_delete", args=[self.user2.pk])

        page = client.get(url)
        assert page.status_code == 200
        assert token.key not in page.content.decode()

        assert client.post(url, {"post": "yes"}).status_code == 302
        assert not User.objects.filter(pk=self.user2.pk).exists()
        assert not MultiToken.objects.filter(pk=token.pk).exists()

    def test_token_pages_stay_closed(self, client, initial_users):
        token = initial_users["token1"]
        client.credentials()
        client.force_login(self.root)

        delete = client.get(reverse("admin:drf_multitokenauth_multitoken_delete", args=[token.pk]))
        assert delete.status_code == 403
        url = reverse("admin:drf_multitokenauth_multitoken_changelist")
        response = client.post(url, {"action": "delete_selected", "_selected_action": [token.pk]}, follow=True)
        assert token.key not in response.content.decode()
        assert MultiToken.objects.filter(pk=token.pk).exists()
