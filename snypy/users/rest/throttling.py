import hashlib

from django.conf import settings
from rest_framework.throttling import SimpleRateThrottle


class AuthRateThrottle(SimpleRateThrottle):
    """
    Limits requests per client address and submitted account.

    Behind a proxy, set NUM_PROXIES. Otherwise all clients share the address of the proxy and
    only the account separates them.
    """

    scope = "auth"

    def get_rate(self):
        return settings.AUTH_THROTTLE_RATE

    def get_cache_key(self, request, view):
        data = request.data if hasattr(request.data, "get") else {}
        account = str(data.get("username") or data.get("email") or "").strip().lower()
        ident = f"{view.__class__.__name__}:{self.get_ident(request)}:{account}"
        return self.cache_format % {"scope": self.scope, "ident": hashlib.sha256(ident.encode()).hexdigest()}


class AuthClientRateThrottle(SimpleRateThrottle):
    """
    Limits requests per client address across all accounts, so that one
    client cannot try a password on many accounts.
    """

    scope = "auth-client"

    def get_rate(self):
        return settings.AUTH_CLIENT_THROTTLE_RATE

    def get_cache_key(self, request, view):
        ident = f"{view.__class__.__name__}:{self.get_ident(request)}"
        return self.cache_format % {"scope": self.scope, "ident": hashlib.sha256(ident.encode()).hexdigest()}


class ResetMailRateThrottle(SimpleRateThrottle):
    """
    Limits password reset mails per address, whoever asks for them.
    """

    scope = "reset-mail"

    def get_rate(self):
        return settings.RESET_MAIL_THROTTLE_RATE

    def get_cache_key(self, request, view):
        data = request.data if hasattr(request.data, "get") else {}
        email = str(data.get("email") or "").strip().lower()

        if not email:
            return None

        return self.cache_format % {"scope": self.scope, "ident": hashlib.sha256(email.encode()).hexdigest()}
