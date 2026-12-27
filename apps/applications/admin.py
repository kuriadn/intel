from django.contrib import admin

from apps.applications.models import APIKey, Application


class APIKeyInline(admin.TabularInline):
    model = APIKey
    extra = 0
    readonly_fields = ("prefix", "key_hash", "created_at", "last_used_at")
    fields = ("name", "prefix", "roles", "is_active", "expires_at", "created_at", "last_used_at")


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "organisation", "default_workspace", "is_active")
    list_filter = ("organisation", "is_active")
    search_fields = ("name", "slug")
    autocomplete_fields = ("organisation", "default_workspace")
    inlines = [APIKeyInline]


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ("name", "prefix", "application", "is_active", "created_at", "last_used_at")
    list_filter = ("is_active", "application__organisation")
    search_fields = ("name", "prefix", "application__name")
    readonly_fields = ("prefix", "key_hash", "created_at", "last_used_at")