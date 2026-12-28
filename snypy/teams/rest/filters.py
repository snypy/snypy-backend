import django_filters

from teams.models import UserTeam


class UserTeamFilter(django_filters.FilterSet):
    user = django_filters.NumberFilter()
    team = django_filters.NumberFilter()

    class Meta:
        model = UserTeam
        fields = [
            "user",
            "team",
        ]
