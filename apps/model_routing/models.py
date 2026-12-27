from django.db import models

from apps.models_registry.models import Model
from apps.organisations.models import Organisation
from apps.workspaces.models import Workspace


class ModelRoute(models.Model):
    """Selects which model to use; workspace/org null = platform default."""

    name = models.CharField(max_length=128)
    organisation = models.ForeignKey(
        Organisation,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="model_routes",
    )
    workspace = models.ForeignKey(
        Workspace,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="model_routes",
    )
    model = models.ForeignKey(Model, on_delete=models.PROTECT, related_name="routes")
    priority = models.IntegerField(default=0)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-priority", "name"]

    def __str__(self) -> str:
        return self.name