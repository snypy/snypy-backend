from django.contrib.auth import get_user_model
from django.db import models
from django.conf import settings

from django_userforeignkey.models.fields import UserForeignKey
from django_userforeignkey.request import get_current_user

from core.models import BaseModel, DateModelMixin
from .managers import TeamManager, UserTeamManger

User = get_user_model()


class Team(BaseModel, DateModelMixin):
    objects = TeamManager()

    users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="teams",
        verbose_name="Users",
        through="UserTeam",
        through_fields=(
            "team",
            "user",
        ),
    )

    name = models.CharField(
        verbose_name="Name",
        max_length=255,
        null=False,
        blank=False,
    )

    def __str__(self):
        return self.name

    def has_other_editor(self, user_team):
        """
        Tell if the team keeps an editor when the given membership is removed or changed
        """
        return self.user_teams.filter(role=UserTeam.ROLE_EDITOR).exclude(pk=user_team.pk).exists()

    def save(self, *args, **kwargs):
        if self.pk is None:
            super().save(*args, **kwargs)
            user = get_current_user()

            if not user.is_anonymous:
                UserTeam.objects.create(user=get_current_user(), team=self, role=UserTeam.ROLE_EDITOR)
        else:
            super().save(*args, **kwargs)


class UserTeam(BaseModel, DateModelMixin):
    objects = UserTeamManger()

    ROLE_EDITOR = "EDITOR"
    ROLE_CONTRIBUTOR = "CONTRIBUTOR"
    ROLE_SUBSCRIBER = "SUBSCRIBER"

    ROLES = (
        (ROLE_EDITOR, "Editor"),
        (ROLE_CONTRIBUTOR, "Contributor"),
        (ROLE_SUBSCRIBER, "Subscriber"),
    )

    user = UserForeignKey(
        verbose_name="User",
        related_name="user_teams",
        on_delete=models.CASCADE,
    )

    team = models.ForeignKey(
        "Team",
        related_name="user_teams",
        verbose_name="Team",
        on_delete=models.CASCADE,
        null=False,
        blank=False,
    )

    role = models.CharField(
        max_length=31,
        choices=ROLES,
        default=ROLE_SUBSCRIBER,
        null=False,
        blank=False,
    )

    class Meta:
        unique_together = (
            "user",
            "team",
        )
