from django.apps import AppConfig


class ModelRoutingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.model_routing"
    label = "model_routing"