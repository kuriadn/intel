from django.contrib import admin

from apps.models_registry.models import Model


@admin.register(Model)
class ModelAdmin(admin.ModelAdmin):
    list_display = ("display_name", "slug", "provider", "provider_model_id", "is_active")
    list_filter = ("provider", "is_active")
    search_fields = ("slug", "display_name", "provider_model_id")
    autocomplete_fields = ("provider",)