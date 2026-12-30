from django.contrib.auth import logout
from rest_framework.authentication import get_authorization_header
from rest_framework.response import Response

from drf_multitokenauth.views import LogoutAndDeleteAuthToken


class LogoutView(LogoutAndDeleteAuthToken):
    """
    Deletes the token of the request. A request that is signed in with a
    session and sends no token ends that session instead.
    """

    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated and not get_authorization_header(request):
            logout(request)
            return Response({"status": "logged out"})

        return super().post(request, *args, **kwargs)
