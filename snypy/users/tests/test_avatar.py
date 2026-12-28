from unittest.mock import patch

import pytest

from django.contrib.auth.models import Permission
from django.urls import reverse

from snippets.models import Snippet


@pytest.mark.django_db
class TestAvatar:
    @pytest.fixture(autouse=True)
    def _setup(self, initial_users):
        self.user1 = initial_users["user1"]
        self.user1.user_permissions.add(Permission.objects.get(codename="view_snippet"))

    def test_avatar_url_falls_back_to_identicon(self):
        url = self.user1.get_avatar(size=25)

        assert url.startswith("https://secure.gravatar.com/avatar/")
        assert "s=25" in url
        assert "d=identicon" in url

    def test_snippet_list_does_not_request_gravatar(self, client):
        Snippet.objects.create(user=self.user1, title="First")
        Snippet.objects.create(user=self.user1, title="Second")

        with patch("django_gravatar.helpers.urlopen") as request:
            response = client.get(reverse("snippet-list"))

        assert response.status_code == 200
        assert request.call_count == 0
