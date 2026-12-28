from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from drf_multitokenauth.models import MultiToken

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    pass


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
        return False

    def has_view_permission(self, request, obj=None):
        return obj is None and request.user.has_perm("drf_multitokenauth.view_multitoken")

    def has_revoke_permission(self, request):
        return request.user.has_perm("drf_multitokenauth.delete_multitoken")

    @admin.action(description="Revoke selected tokens", permissions=["revoke"])
    def revoke(self, request, queryset):
        count, _ = queryset.delete()
        self.message_user(request, f"{count} token(s) revoked.")
