from django.db import models

from apps.organisations.models import Organisation


class Workspace(models.Model):
    """Operational context within an organisation."""

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="workspaces",
    )
    slug = models.SlugField(max_length=64)
    name = models.CharField(max_length=255)
    external_id = models.CharField(
        max_length=128,
        blank=True,
        default="",
        help_text="Fayvad Identity workspace id when linked.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["organisation__name", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organisation", "slug"],
                name="workspaces_unique_slug_per_org",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.organisation.slug}/{self.slug}"