import pytest

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client

User = get_user_model()

URL = "/admin/login/"
PASSWORD = "a-long-admin-password"


@pytest.fixture
def staff(db):
    cache.clear()
    yield User.objects.create_superuser("root", "root@test.com", PASSWORD)
    cache.clear()


@pytest.mark.django_db
class TestAdminLoginLimit:
    def test_wrong_passwords_are_limited(self, staff, settings):
        settings.ADMIN_LOGIN_ATTEMPTS = 3
        browser = Client()

        for _ in range(3):
            assert browser.post(URL, {"username": "root", "password": "wrong"}).status_code == 200

        assert browser.post(URL, {"username": "root", "password": "wrong"}).status_code == 429
        assert browser.post(URL, {"username": "root", "password": PASSWORD}).status_code == 429

    def test_other_address_is_not_locked(self, staff, settings):
        settings.ADMIN_LOGIN_ATTEMPTS = 3
        browser = Client()

        for _ in range(4):
            browser.post(URL, {"username": "root", "password": "wrong"})

        response = Client(REMOTE_ADDR="10.1.2.3").post(URL, {"username": "root", "password": PASSWORD})
        assert response.status_code == 302

    def test_success_resets_the_count(self, staff, settings):
        settings.ADMIN_LOGIN_ATTEMPTS = 3
        browser = Client()

        for _ in range(2):
            browser.post(URL, {"username": "root", "password": "wrong"})

        assert browser.post(URL, {"username": "root", "password": PASSWORD}).status_code == 302
        browser.logout()

        for _ in range(3):
            assert browser.post(URL, {"username": "root", "password": "wrong"}).status_code == 200

    def test_login_page_still_opens(self, staff):
        assert Client().get(URL).status_code == 200
