from django.db import models

from apps.providers.models import ModelProvider


class Model(models.Model):
    provider = models.ForeignKey(
        ModelProvider,
        on_delete=models.PROTECT,
        related_name="models",
    )
    slug = models.SlugField(max_length=64)
    provider_model_id = models.CharField(
        max_length=128,
        help_text="Model id sent to the provider API.",
    )
    display_name = models.CharField(max_length=255)
    capabilities = models.JSONField(default=list)
    context_window = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["provider__name", "display_name"]
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "slug"],
                name="models_unique_slug_per_provider",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.provider.slug}/{self.slug}"