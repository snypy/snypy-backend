import pytest

from django.contrib.auth.models import Permission
from django.urls import reverse

from snippets.models import Label, Snippet
from teams.models import Team


@pytest.mark.django_db
class TestFilterScope:
    @pytest.fixture(autouse=True)
    def _setup(self, initial_users):
        self.user1 = initial_users["user1"]
        self.user1.user_permissions.set(
            Permission.objects.filter(
                codename__in=["view_snippet", "view_file", "view_label", "view_snippetlabel", "view_userteam"]
            )
        )
        other = initial_users["user2"]
        self.snippet = Snippet.objects.create(user=other, title="Foreign title")
        self.label = Label.objects.create(user=other, name="Foreign label")
        self.team = Team.objects.create(name="Foreign team")

    @pytest.mark.parametrize("route", ["snippet", "file", "label", "snippetlabel", "userteam"])
    def test_foreign_objects_are_not_offered(self, client, route):
        response = client.get(reverse(f"{route}-list"), HTTP_ACCEPT="text/html,*/*;q=0.8")
        assert response.status_code == 200
        assert b"Foreign" not in response.content

    def test_foreign_objects_look_like_missing_ones(self, client):
        for route, param, pk in (
            ("file", "snippet", self.snippet.pk),
            ("snippet", "labels", self.label.pk),
            ("snippet", "team", self.team.pk),
            ("label", "team", self.team.pk),
            ("snippetlabel", "label", self.label.pk),
            ("userteam", "team", self.team.pk),
        ):
            url = reverse(f"{route}-list")
            foreign, missing = client.get(url, {param: pk}), client.get(url, {param: 99999})
            assert foreign.status_code == missing.status_code
            assert foreign.status_code == 400 or foreign.json() == missing.json() == []

    def test_public_snippets_work_without_login(self, client):
        public = Snippet.objects.create(user=self.user1, title="Public title", visibility=Snippet.VISIBILITY_PUBLIC)
        client.credentials()

        assert client.get(reverse("snippet-detail", kwargs={"pk": public.pk})).status_code == 200
        assert client.get(reverse("snippet-detail", kwargs={"pk": self.snippet.pk})).status_code == 404
        assert client.get(reverse("file-list")).status_code == 200
        assert client.get(reverse("language-list")).status_code == 200

        response = client.get(reverse("file-list"), {"snippet": public.pk}, HTTP_ACCEPT="text/html,*/*;q=0.8")
        assert response.status_code == 200
        assert b"Foreign" not in response.content
