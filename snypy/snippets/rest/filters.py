import django_filters

from snippets.models import File, Snippet, Label, SnippetLabel
from snippets.models.models import SnippetFavorite


def viewable_labels(request):
    return Label.objects.viewable()


class FileFilter(django_filters.FilterSet):
    snippet = django_filters.NumberFilter()

    class Meta:
        model = File
        fields = [
            "snippet",
            "language",
        ]


class SnippetFilter(django_filters.FilterSet):
    labels = django_filters.ModelMultipleChoiceFilter(queryset=viewable_labels)
    user = django_filters.NumberFilter()
    team = django_filters.NumberFilter()

    favorite = django_filters.BooleanFilter(
        method="filter_is_favorite",
        label="Is favorite?",
    )

    labeled = django_filters.BooleanFilter(
        method="filter_is_labeled",
        label="Is labeled?",
    )

    team_is_null = django_filters.BooleanFilter(
        method="filter_team_is_null",
        label="Team is None",
    )

    # ToDo: Add after shares app
    # shared_to = django_filters.NumberFilter(field_name="shared__user")
    # shared_from = django_filters.NumberFilter(field_name="shared__user")

    class Meta:
        model = Snippet
        fields = [
            "labels",
            "visibility",
            "files__language",
            "user",
            "team",
        ]

    def filter_is_favorite(self, queryset, name, value):
        favorite_pks = SnippetFavorite.objects.viewable().values_list("snippet_id", flat=True)
        if value:
            return queryset.filter(pk__in=favorite_pks)

        return queryset.exclude(pk__in=favorite_pks)

    def filter_is_labeled(self, queryset, name, value):
        if value:
            return queryset.exclude(labels=None)

        return queryset.filter(labels=None)

    def filter_team_is_null(self, queryset, name, value):
        return queryset.filter(
            team__isnull=value,
        )


class LabelFilter(django_filters.FilterSet):
    team = django_filters.NumberFilter()

    user = django_filters.NumberFilter(
        method="filter_user",
        label="User",
    )

    class Meta:
        model = Label
        fields = [
            "user",
            "team",
        ]

    def filter_user(self, queryset, name, value):
        return queryset.filter(
            user=value,
            team=None,
        )


class SnippetLabelFilter(django_filters.FilterSet):
    snippet = django_filters.NumberFilter()
    label = django_filters.NumberFilter()

    class Meta:
        model = SnippetLabel
        fields = [
            "snippet",
            "label",
        ]
