from django.contrib import admin

from apps.organisations.models import Organisation


@admin.register(Organisation)
class OrganisationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "external_id", "is_active", "created_at")
    search_fields = ("name", "slug", "external_id")
    prepopulated_fields = {"slug": ("name",)}