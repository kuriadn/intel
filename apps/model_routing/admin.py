from django.contrib import admin

from apps.model_routing.models import ModelRoute


@admin.register(ModelRoute)
class ModelRouteAdmin(admin.ModelAdmin):
    list_display = ("name", "model", "is_default", "priority", "is_active")
    list_filter = ("is_active", "is_default")
    autocomplete_fields = ("model", "organisation", "workspace")