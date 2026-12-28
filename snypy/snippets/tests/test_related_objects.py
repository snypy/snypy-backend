import pytest

from django.contrib.auth.models import Permission
from django.urls import reverse

from snippets.models import File, Label, Language, Snippet, SnippetLabel


@pytest.mark.django_db
class TestRelatedObjects:
    @pytest.fixture(autouse=True)
    def _setup(self, initial_users):
        self.user1 = initial_users["user1"]
        self.user1.user_permissions.set(
            Permission.objects.filter(content_type__app_label="snippets").exclude(codename="add_language")
        )
        other = initial_users["user2"]
        self.language = Language.objects.create(name="Python")
        self.own = Snippet.objects.create(user=self.user1, title="Own")
        self.foreign = {
            visibility: Snippet.objects.create(user=other, title=visibility, visibility=visibility)
            for visibility in ("PRIVATE", "PUBLIC")
        }
        self.own_label = Label.objects.create(user=self.user1, name="Own")
        self.foreign_label = Label.objects.create(user=other, name="Foreign")

    def file_data(self, snippet):
        return {"snippet": snippet.pk, "language": self.language.pk, "name": "main.py", "content": "x"}

    def test_create_file(self, client):
        url = reverse("file-list")
        assert client.post(url, self.file_data(self.own)).status_code == 201
        for snippet in self.foreign.values():
            assert client.post(url, self.file_data(snippet)).status_code == 400
            assert snippet.files.count() == 0

    def test_move_file(self, client):
        file = File.objects.create(snippet=self.own, language=self.language, name="main.py")
        url = reverse("file-detail", kwargs={"pk": file.pk})
        assert client.patch(url, {"snippet": self.foreign["PRIVATE"].pk}).status_code == 400

    def test_snippet_labels(self, client):
        url = reverse("snippet-detail", kwargs={"pk": self.own.pk})
        assert client.patch(url, {"labels": [self.own_label.pk]}, format="json").status_code == 200
        assert client.patch(url, {"labels": [self.foreign_label.pk]}, format="json").status_code == 400

    def test_snippet_label(self, client):
        url = reverse("snippetlabel-list")
        assert client.post(url, {"snippet": self.own.pk, "label": self.own_label.pk}).status_code == 201
        assert client.post(url, {"snippet": self.own.pk, "label": self.foreign_label.pk}).status_code == 400
        assert client.post(url, {"snippet": self.foreign["PUBLIC"].pk, "label": self.own_label.pk}).status_code == 400
        assert SnippetLabel.objects.count() == 1
