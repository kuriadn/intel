from django.contrib import admin

from apps.providers.models import ModelProvider


@admin.register(ModelProvider)
class ModelProviderAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "adapter_kind", "is_active")
    list_filter = ("is_active", "adapter_kind")
    search_fields = ("name", "slug")