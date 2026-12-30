import pytest

from django.contrib.auth.models import Permission
from django.urls import reverse

from teams.models import Team, UserTeam


@pytest.fixture
def team_with_editor(initial_users, auth_user1):
    for codename in ("view_userteam", "change_userteam", "delete_userteam"):
        initial_users["user1"].user_permissions.add(Permission.objects.get(codename=codename))

    team = Team.objects.create(name="Team 1")
    editor = UserTeam.objects.create(team=team, user=initial_users["user1"], role=UserTeam.ROLE_EDITOR)
    return {"team": team, "editor": editor, "url": reverse("userteam-detail", kwargs={"pk": editor.pk})}


@pytest.mark.django_db
class TestLastTeamEditor:
    def test_last_editor_cannot_change_role(self, client, initial_users, team_with_editor):
        response = client.patch(team_with_editor["url"], {"role": UserTeam.ROLE_SUBSCRIBER})
        assert response.status_code == 400
        team_with_editor["editor"].refresh_from_db()
        assert team_with_editor["editor"].role == UserTeam.ROLE_EDITOR

    def test_last_editor_cannot_be_removed(self, client, initial_users, team_with_editor):
        response = client.delete(team_with_editor["url"])
        assert response.status_code == 400
        assert UserTeam.objects.filter(pk=team_with_editor["editor"].pk).exists()

    def test_editor_can_change_role_with_second_editor(self, client, initial_users, team_with_editor):
        UserTeam.objects.create(team=team_with_editor["team"], user=initial_users["user2"], role=UserTeam.ROLE_EDITOR)

        response = client.patch(team_with_editor["url"], {"role": UserTeam.ROLE_SUBSCRIBER})
        assert response.status_code == 200

    def test_editor_can_be_removed_with_second_editor(self, client, initial_users, team_with_editor):
        UserTeam.objects.create(team=team_with_editor["team"], user=initial_users["user2"], role=UserTeam.ROLE_EDITOR)

        response = client.delete(team_with_editor["url"])
        assert response.status_code == 204
