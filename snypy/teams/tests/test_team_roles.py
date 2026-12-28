import pytest

from django.contrib.auth.models import Permission
from django.urls import reverse

from teams.models import Team, UserTeam


@pytest.mark.django_db
class TestTeamRoles:
    @pytest.fixture(autouse=True)
    def _setup(self, initial_users):
        self.user1 = initial_users["user1"]
        self.user1.user_permissions.set(Permission.objects.filter(content_type__app_label="teams"))
        self.team = Team.objects.create(name="Team")
        self.other = UserTeam.objects.create(user=initial_users["user2"], team=self.team, role=UserTeam.ROLE_EDITOR)
        self.url = reverse("team-detail", kwargs={"pk": self.team.pk})

    @pytest.mark.parametrize("role", [UserTeam.ROLE_SUBSCRIBER, UserTeam.ROLE_CONTRIBUTOR])
    def test_other_roles_cannot_change_team(self, client, role):
        own = UserTeam.objects.create(user=self.user1, team=self.team, role=role)
        assert client.patch(self.url, {"name": "New"}).status_code == 403
        assert client.delete(self.url).status_code == 403
        assert client.delete(reverse("userteam-detail", kwargs={"pk": self.other.pk})).status_code == 403
        # Leaving is always possible
        assert client.delete(reverse("userteam-detail", kwargs={"pk": own.pk})).status_code == 204

    def test_editor_can_change_team(self, client):
        UserTeam.objects.create(user=self.user1, team=self.team, role=UserTeam.ROLE_EDITOR)
        assert client.patch(self.url, {"name": "New"}).status_code == 200
        assert client.delete(self.url).status_code == 204
