import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_cors_is_limited_to_the_api(client):
    api = client.get(reverse("language-list"), HTTP_ORIGIN="http://localhost")
    assert api["Access-Control-Allow-Origin"] == "http://localhost"
    assert "Access-Control-Allow-Credentials" not in api

    admin = client.get(reverse("admin:login"), HTTP_ORIGIN="http://localhost")
    assert "Access-Control-Allow-Origin" not in admin
