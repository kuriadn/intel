import uuid

from django.db import models

from apps.applications.models import Application
from apps.models_registry.models import Model
from apps.organisations.models import Organisation
from apps.providers.models import ModelProvider
from apps.workspaces.models import Workspace


class IntelligenceExecution(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="intelligence_executions",
    )
    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="intelligence_executions",
    )
    workspace = models.ForeignKey(
        Workspace,
        on_delete=models.CASCADE,
        related_name="intelligence_executions",
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
    )
    task_description = models.TextField()
    input_data = models.JSONField(default=dict, blank=True)
    result_text = models.TextField(blank=True, default="")
    result_payload = models.JSONField(null=True, blank=True)
    error_message = models.TextField(blank=True, default="")
    provider = models.ForeignKey(
        ModelProvider,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="executions",
    )
    model = models.ForeignKey(
        Model,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="executions",
    )
    prompt_tokens = models.PositiveIntegerField(null=True, blank=True)
    completion_tokens = models.PositiveIntegerField(null=True, blank=True)
    total_tokens = models.PositiveIntegerField(null=True, blank=True)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.public_id} ({self.status})"


class UsageRecord(models.Model):
    execution = models.OneToOneField(
        IntelligenceExecution,
        on_delete=models.CASCADE,
        related_name="usage",
    )
    prompt_tokens = models.PositiveIntegerField(default=0)
    completion_tokens = models.PositiveIntegerField(default=0)
    total_tokens = models.PositiveIntegerField(default=0)
    provider_slug = models.CharField(max_length=64, blank=True, default="")
    model_slug = models.CharField(max_length=128, blank=True, default="")
    recorded_at = models.DateTimeField(auto_now_add=True)