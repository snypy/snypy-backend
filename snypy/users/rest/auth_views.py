from drf_multitokenauth.views import LoginAndObtainAuthToken
from rest_registration.api.views.register import RegisterView

from .throttling import AuthRateThrottle


class ThrottledLoginView(LoginAndObtainAuthToken):
    throttle_classes = (AuthRateThrottle,)


class ThrottledRegisterView(RegisterView):
    throttle_classes = (AuthRateThrottle,)
