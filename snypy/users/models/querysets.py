from django_userforeignkey.request import get_current_user

from core.models.querysets import BaseQuerySet


class UserQuerySet(BaseQuerySet):
    def editable(self):
        """Staff and superuser accounts can only be managed by superusers"""
        user = get_current_user()
        if user.is_superuser:
            return self.viewable()
        return self.viewable().filter(is_staff=False, is_superuser=False)
