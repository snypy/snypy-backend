import pytest

from django.core.cache import cache
from django.urls import reverse


@pytest.mark.django_db
class TestThrottling:
    @pytest.fixture(autouse=True)
    def _setup(self, client, settings):
        client.credentials()
        cache.clear()
        settings.AUTH_THROTTLE_RATE = "2/min"
        yield
        cache.clear()

    @pytest.mark.parametrize(
        "route, field",
        [
            ("multi_token_auth:auth-login", "username"),
            ("register", "username"),
            ("password_reset:reset-password-request", "email"),
        ],
    )
    def test_limit_per_account(self, client, route, field):
        url = reverse(route)

        def status(value, address="10.0.0.1"):
            return client.post(url, {field: value, "password": "wrong"}, HTTP_X_FORWARDED_FOR=address).status_code

        assert [status("a@test.com") == 429 for _ in range(3)] == [False, False, True]
        # A forged header does not help, other accounts are not affected
        assert status("A@test.com", "10.0.0.2") == 429
        assert status("b@test.com") != 429
