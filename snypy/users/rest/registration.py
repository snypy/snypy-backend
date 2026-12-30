from django.contrib.auth import get_user_model
from django.contrib.auth.validators import ASCIIUsernameValidator
from django.utils import timezone
from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers
from rest_registration.api.serializers import DefaultRegisterUserSerializer
from rest_registration.api.views.register import VerifyRegistrationView
from rest_registration.exceptions import SignatureInvalid

User = get_user_model()


# Keep the name, it is part of the generated REST client
@extend_schema_serializer(component_name="DefaultRegisterUser")
class RegisterUserSerializer(DefaultRegisterUserSerializer):
    def validate_username(self, value):
        # Names that differ only in case or use look-alike letters are hard to tell apart
        ASCIIUsernameValidator()(value)

        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("A user with that username already exists.")
        return value

    def validate_email(self, value):
        if value and User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with that email already exists.")
        return value


class VerifyRegistrationOnceView(VerifyRegistrationView):
    """Accepts a verification link once, so that it cannot reactivate a disabled account"""

    def post(self, request):
        user_id = str(request.data.get("user_id", "")) if hasattr(request.data, "get") else ""

        # Only the plain number is accepted, so that no other spelling of an id skips the check below
        if not (user_id.isascii() and user_id.isdecimal()):
            raise SignatureInvalid()

        user = User.objects.filter(pk=user_id)

        if user.filter(verified_date__isnull=False).exists():
            raise SignatureInvalid()

        response = super().post(request)
        user.update(verified_date=timezone.now())
        return response
