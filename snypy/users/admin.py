from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.core.exceptions import PermissionDenied
from django.utils.html import format_html
from drf_multitokenauth.models import MultiToken

User = get_user_model()


def hide_token_keys(entries):
    """Replaces the tokens in a list of objects to delete, because str() of a token is its key"""
    label = f"{MultiToken._meta.verbose_name.capitalize()}: "
    return [
        (
            hide_token_keys(entry)
            if isinstance(entry, (list, tuple))
            else f"{label}(hidden)" if str(entry).startswith(label) else entry
        )
        for entry in entries
    ]


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    def get_deleted_objects(self, objs, request):
        to_delete, model_count, perms_needed, protected = super().get_deleted_objects(objs, request)
        return hide_token_keys(to_delete), model_count, perms_needed, protected


admin.site.unregister(MultiToken)


@admin.register(MultiToken)
class MultiTokenAdmin(admin.ModelAdmin):
    """Lists tokens without their key. The key is part of str(), so there are no object pages."""

    list_display = ("user", "name", "created", "last_known_ip", "user_agent")
    list_display_links = None
    list_select_related = ("user",)
    search_fields = ("user__username", "name")
    actions = ["revoke"]

    @admin.display(description="")
    def action_checkbox(self, obj):
        # The default label contains str(obj)
        return format_html(
            '<input type="checkbox" name="{}" value="{}" class="action-select">', ACTION_CHECKBOX_NAME, obj.pk
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        # Needed to delete a user together with their tokens. The pages that would show a key stay closed.
        return request.user.has_perm("drf_multitokenauth.delete_multitoken")

    def delete_view(self, request, object_id, extra_context=None):
        raise PermissionDenied

    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions

    def has_view_permission(self, request, obj=None):
        return obj is None and request.user.has_perm("drf_multitokenauth.view_multitoken")

    def has_revoke_permission(self, request):
        return request.user.has_perm("drf_multitokenauth.delete_multitoken")

    @admin.action(description="Revoke selected tokens", permissions=["revoke"])
    def revoke(self, request, queryset):
        count, _ = queryset.delete()
        self.message_user(request, f"{count} token(s) revoked.")
