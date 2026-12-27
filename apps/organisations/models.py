from django.db import models


class Organisation(models.Model):
    """Tenant organisation."""

    slug = models.SlugField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    external_id = models.CharField(
        max_length=128,
        blank=True,
        default="",
        help_text="Fayvad Identity organisation id when linked.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name