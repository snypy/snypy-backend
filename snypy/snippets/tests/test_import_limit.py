import pytest

from django.contrib.auth.models import Permission
from django.urls import reverse

from snippets.models import Language, Snippet


@pytest.mark.django_db
def test_import_is_limited(client, initial_users):
    initial_users["user1"].user_permissions.set(Permission.objects.filter(codename__in=["add_snippet", "add_label"]))
    data = {"format": "snypy-export", "version": 1, "snippets": [{"title": "x"}] * 1001}
    response = client.post(reverse("snippet-import"), data, format="json")
    assert response.status_code == 400
    assert Snippet.objects.count() == 0

    data["snippets"].pop()
    assert client.post(reverse("snippet-import"), data, format="json").status_code == 201


@pytest.mark.django_db
def test_files_per_snippet_are_limited(client, initial_users):
    initial_users["user1"].user_permissions.set(Permission.objects.filter(codename__in=["add_snippet", "add_label"]))
    file = {"name": "a.py", "language": "Python", "content": ""}
    data = {"format": "snypy-export", "version": 1, "snippets": [{"title": "x", "files": [file] * 501}]}

    response = client.post(reverse("snippet-import"), data, format="json")
    assert response.status_code == 400
    assert Snippet.objects.count() == 0


@pytest.mark.django_db
def test_files_per_import_are_limited(client, initial_users):
    initial_users["user1"].user_permissions.set(Permission.objects.filter(codename__in=["add_snippet", "add_label"]))
    file = {"name": "a.py", "language": "Python", "content": ""}
    data = {"format": "snypy-export", "version": 1, "snippets": [{"title": "x", "files": [file] * 500}] * 21}

    response = client.post(reverse("snippet-import"), data, format="json")
    assert response.status_code == 400
    assert Snippet.objects.count() == 0


@pytest.mark.django_db
def test_files_of_a_new_snippet_are_limited(client, initial_users):
    initial_users["user1"].user_permissions.set(Permission.objects.filter(codename__in=["add_snippet"]))
    language = Language.objects.create(name="Python")
    data = {"title": "x", "files": [{"name": "a.py", "language": language.pk, "content": ""}] * 501}

    response = client.post(reverse("snippet-list"), data, format="json")
    assert response.status_code == 400
    assert "500" in str(response.json()["files"])
    assert Snippet.objects.count() == 0

    data["files"] = data["files"][:2]
    assert client.post(reverse("snippet-list"), data, format="json").status_code == 201
