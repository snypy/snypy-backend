from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from drf_multitokenauth.coreauthentication import MultiTokenAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ExpiringMultiTokenAuthentication(MultiTokenAuthentication):
    """Rejects and deletes tokens older than AUTH_TOKEN_MAX_AGE_DAYS"""

    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)
        max_age = settings.AUTH_TOKEN_MAX_AGE_DAYS
        if max_age and token.created < timezone.now() - timedelta(days=max_age):
            token.delete()
            raise AuthenticationFailed("Token expired.")
        return user, token
