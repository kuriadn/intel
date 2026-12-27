from __future__ import annotations

import time
from typing import Any

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from apps.applications.models import Application
from apps.intelligence.models import IntelligenceExecution, UsageRecord
from apps.model_routing.models import ModelRoute
from apps.models_registry.models import Model
from apps.organisations.models import Organisation
from apps.workspaces.models import Workspace
from core.interfaces.identity import ResolvedIdentity
from core.interfaces.providers import ChatMessage
from core.providers.loader import build_adapter


class IntelligenceExecutionError(Exception):
    pass


def select_model(
    *,
    organisation: Organisation,
    workspace: Workspace,
    model_slug: str | None = None,
) -> Model:
    if model_slug:
        model = (
            Model.objects.select_related("provider")
            .filter(slug=model_slug, is_active=True, provider__is_active=True)
            .first()
        )
        if model is None:
            raise IntelligenceExecutionError(f"Unknown or inactive model slug: {model_slug}")
        return model

    route = (
        ModelRoute.objects.select_related("model", "model__provider")
        .filter(is_active=True, model__is_active=True, model__provider__is_active=True)
        .filter(Q(organisation=organisation) | Q(organisation__isnull=True))
        .filter(Q(workspace=workspace) | Q(workspace__isnull=True))
        .order_by("-is_default", "-priority")
        .first()
    )
    if route is None:
        raise IntelligenceExecutionError("No active model route configured.")
    return route.model


def execute_intelligence_sync(
    *,
    identity: ResolvedIdentity,
    application: Application,
    organisation: Organisation,
    workspace: Workspace,
    task_description: str,
    input_data: dict[str, Any] | None = None,
    model_slug: str | None = None,
    max_output_tokens: int | None = 1024,
) -> IntelligenceExecution:
    if not task_description.strip():
        raise IntelligenceExecutionError("task_description is required.")

    model = select_model(
        organisation=organisation,
        workspace=workspace,
        model_slug=model_slug,
    )
    execution = IntelligenceExecution.objects.create(
        application=application,
        organisation=organisation,
        workspace=workspace,
        status=IntelligenceExecution.Status.RUNNING,
        task_description=task_description,
        input_data=input_data or {},
        model=model,
        provider=model.provider,
    )

    user_content = task_description
    if input_data:
        user_content = f"{task_description}\n\nInput:\n{input_data}"

    messages = [
        ChatMessage(
            role="system",
            content=(
                "You are Fayvad Intelligence. Respond helpfully and concisely. "
                "If the task requires structured data, return clear JSON in the reply."
            ),
        ),
        ChatMessage(role="user", content=user_content),
    ]

    started = time.perf_counter()
    try:
        adapter = build_adapter(model.provider)
        generation = adapter.generate_chat(
            model_id=model.provider_model_id,
            messages=messages,
            max_tokens=max_output_tokens,
        )
        latency_ms = int((time.perf_counter() - started) * 1000)
        with transaction.atomic():
            execution.status = IntelligenceExecution.Status.COMPLETED
            execution.result_text = generation.text
            execution.result_payload = {
                "text": generation.text,
                "model": generation.model_id,
                "provider": generation.provider_slug,
            }
            execution.prompt_tokens = generation.prompt_tokens
            execution.completion_tokens = generation.completion_tokens
            execution.total_tokens = generation.total_tokens
            execution.latency_ms = latency_ms
            execution.completed_at = timezone.now()
            execution.save()
            UsageRecord.objects.update_or_create(
                execution=execution,
                defaults={
                    "prompt_tokens": generation.prompt_tokens or 0,
                    "completion_tokens": generation.completion_tokens or 0,
                    "total_tokens": generation.total_tokens or 0,
                    "provider_slug": generation.provider_slug,
                    "model_slug": model.slug,
                },
            )
        return execution
    except Exception as exc:
        latency_ms = int((time.perf_counter() - started) * 1000)
        execution.status = IntelligenceExecution.Status.FAILED
        execution.error_message = str(exc)
        execution.latency_ms = latency_ms
        execution.completed_at = timezone.now()
        execution.save(update_fields=[
            "status",
            "error_message",
            "latency_ms",
            "completed_at",
        ])
        return execution