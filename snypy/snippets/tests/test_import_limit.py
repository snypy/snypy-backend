import pytest

from django.contrib.auth.models import Permission
from django.urls import reverse

from snippets.models import Snippet


@pytest.mark.django_db
def test_import_is_limited(client, initial_users):
    initial_users["user1"].user_permissions.set(Permission.objects.filter(codename__in=["add_snippet", "add_label"]))
    data = {"format": "snypy-export", "version": 1, "snippets": [{"title": "x"}] * 1001}
    response = client.post(reverse("snippet-import"), data, format="json")
    assert response.status_code == 400
    assert Snippet.objects.count() == 0

    data["snippets"].pop()
    assert client.post(reverse("snippet-import"), data, format="json").status_code == 201
