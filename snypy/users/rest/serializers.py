from django.contrib.auth import get_user_model
from django_gravatar.helpers import get_gravatar_url
from rest_framework.fields import SerializerMethodField

from core.rest.serializers import BaseSerializer

User = get_user_model()


class UserSerializer(BaseSerializer):
    avatar = SerializerMethodField()

    class Meta:
        model = User
        fields = ("pk", "url", "username", "email", "is_staff", "avatar")
        read_only_fields = ("is_staff",)

    def to_representation(self, instance):
        """Show the address only to its owner and to users who manage accounts"""
        data = super().to_representation(instance)
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if user is None or (user.pk != instance.pk and not user.has_perm("users.change_user")):
            data["email"] = ""
        return data

    def get_avatar(self, obj):
        return obj.get_avatar(size=100)
