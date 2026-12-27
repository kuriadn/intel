from django.core.management.base import BaseCommand

from apps.model_routing.models import ModelRoute
from apps.models_registry.models import Model
from apps.providers.models import ModelProvider


class Command(BaseCommand):
    help = "Seed dev model providers, models, and default route."

    def handle(self, *args, **options):
        gemini, _ = ModelProvider.objects.update_or_create(
            slug="gemini",
            defaults={
                "name": "Google Gemini",
                "adapter_kind": "openai_compat",
                "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
                "api_key_env": "GEMINI_API_KEY",
                "is_active": True,
            },
        )
        groq, _ = ModelProvider.objects.update_or_create(
            slug="groq",
            defaults={
                "name": "Groq",
                "adapter_kind": "openai_compat",
                "base_url": "https://api.groq.com/openai/v1",
                "api_key_env": "GROQ_API_KEY",
                "is_active": True,
            },
        )

        gemini_flash, _ = Model.objects.update_or_create(
            provider=gemini,
            slug="flash",
            defaults={
                "provider_model_id": "gemini-2.0-flash",
                "display_name": "Gemini 2.0 Flash",
                "capabilities": ["text"],
                "is_active": True,
            },
        )
        Model.objects.update_or_create(
            provider=groq,
            slug="llama",
            defaults={
                "provider_model_id": "llama-3.3-70b-versatile",
                "display_name": "Llama 3.3 70B (Groq)",
                "capabilities": ["text"],
                "is_active": True,
            },
        )

        ModelRoute.objects.update_or_create(
            name="dev-default-gemini-flash",
            organisation=None,
            workspace=None,
            defaults={
                "model": gemini_flash,
                "priority": 100,
                "is_default": True,
                "is_active": True,
            },
        )

        self.stdout.write(self.style.SUCCESS("Dev models and default route ready."))