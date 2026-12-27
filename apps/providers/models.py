from django.db import models


class ModelProvider(models.Model):
    slug = models.SlugField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    adapter_kind = models.CharField(max_length=64, default="openai_compat")
    base_url = models.URLField(blank=True, default="")
    api_key_env = models.CharField(
        max_length=128,
        help_text="Environment variable name holding the API key.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name