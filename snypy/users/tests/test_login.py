import pytest

from django.urls import reverse
from drf_multitokenauth.models import MultiToken


@pytest.mark.django_db
def test_login_with_long_user_agent(client):
    response = client.post(
        reverse("multi_token_auth:auth-login"),
        {"username": "user1", "password": "you_cannot_read_this"},
        HTTP_USER_AGENT="x" * 400,
    )
    assert response.status_code == 200
    assert len(MultiToken.objects.get(key=response.json()["token"]).user_agent) == 256
