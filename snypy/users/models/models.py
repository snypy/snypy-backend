from django.contrib.auth.models import AbstractUser
from django_gravatar.helpers import get_gravatar_url

from .managers import UserManager


class User(AbstractUser):
    objects = UserManager()

    def get_avatar(self, size=25):
        # Gravatar serves the identicon itself if the user has no avatar, so
        # there is no need to check for one with a request per user.
        return get_gravatar_url(self.email, size=size, default="identicon")
