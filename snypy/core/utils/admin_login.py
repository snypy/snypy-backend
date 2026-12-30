import hashlib
from functools import wraps

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse


def _cache_key(request):
    username = request.POST.get("username", "").strip().lower()
    client = request.META.get("REMOTE_ADDR", "")
    digest = hashlib.sha256(f"{client}|{username}".encode()).hexdigest()
    return f"admin-login:{digest}"


def limit_admin_login(view):
    """
    Limits failed sign-ins to the admin per user name and client address.

    The count is kept per pair, so tries from one address do not lock the
    account for other addresses. It lives in the default cache; with the
    local-memory cache each worker process counts on its own.
    """

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.method != "POST":
            return view(request, *args, **kwargs)

        key = _cache_key(request)

        if cache.get(key, 0) >= settings.ADMIN_LOGIN_ATTEMPTS:
            return HttpResponse(
                "Too many sign-in attempts. Try again later.",
                status=429,
                content_type="text/plain",
            )

        response = view(request, *args, **kwargs)

        if request.user.is_authenticated:
            cache.delete(key)
        else:
            cache.set(key, cache.get(key, 0) + 1, settings.ADMIN_LOGIN_LOCK_SECONDS)

        return response

    return wrapper
