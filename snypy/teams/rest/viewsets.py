from django.db.models import Count, Case, When, F, CharField

from rest_framework.exceptions import ValidationError

from core.rest.viewsets import BaseModelViewSet

from ..models import Team, UserTeam
from .filters import UserTeamFilter
from .serializers import TeamSerializer, UserTeamSerializer


class TeamViewSet(BaseModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer


class UserTeamViewSet(BaseModelViewSet):
    queryset = UserTeam.objects.all()
    serializer_class = UserTeamSerializer
    filterset_class = UserTeamFilter

    def get_queryset(self):
        return (
            self.queryset.viewable()
            .select_related("user")
            .annotate(
                snippet_count=Count(
                    Case(
                        When(team__snippets__user=F("user"), then=1),
                        output_field=CharField(),
                    )
                )
            )
        )

    def perform_destroy(self, instance):
        if instance.role == UserTeam.ROLE_EDITOR and not instance.team.has_other_editor(instance):
            raise ValidationError({"role": ["A team needs at least one editor"]})

        super().perform_destroy(instance)
