from django.contrib import admin

from apps.workspaces.models import Workspace


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "organisation", "is_active", "created_at")
    list_filter = ("organisation", "is_active")
    search_fields = ("name", "slug", "organisation__name")
    autocomplete_fields = ("organisation",)