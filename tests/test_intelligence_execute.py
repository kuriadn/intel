from unittest.mock import MagicMock, patch

import pytest
from django.urls import reverse

from apps.applications.models import APIKey, Application
from apps.intelligence.models import IntelligenceExecution
from apps.model_routing.models import ModelRoute
from apps.models_registry.models import Model
from apps.organisations.models import Organisation
from apps.providers.models import ModelProvider
from apps.workspaces.models import Workspace
from core.interfaces.providers import TextGenerationResult


@pytest.fixture
def api_client_with_key(db):
    org = Organisation.objects.create(slug="exec-org", name="Exec Org")
    workspace = Workspace.objects.create(organisation=org, slug="main", name="Main")
    app = Application.objects.create(
        organisation=org,
        slug="exec-app",
        name="Exec App",
        default_workspace=workspace,
    )
    _, raw_key = APIKey.create_key(application=app, name="exec", roles=["developer"])
    provider = ModelProvider.objects.create(
        slug="test-provider",
        name="Test",
        adapter_kind="openai_compat",
        base_url="https://example.invalid",
        api_key_env="TEST_KEY",
    )
    model = Model.objects.create(
        provider=provider,
        slug="test-model",
        provider_model_id="test",
        display_name="Test",
    )
    ModelRoute.objects.create(
        name="test-route",
        model=model,
        is_default=True,
        priority=1,
    )
    from rest_framework.test import APIClient

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {raw_key}")
    return client, org, workspace


@pytest.mark.django_db
@patch("core.execution.service.build_adapter")
def test_intelligence_execute_success(mock_build, api_client_with_key):
    client, org, workspace = api_client_with_key
    adapter = MagicMock()
    adapter.generate_chat.return_value = TextGenerationResult(
        text="Hello from model",
        model_id="test",
        provider_slug="test-provider",
        prompt_tokens=10,
        completion_tokens=5,
        total_tokens=15,
    )
    mock_build.return_value = adapter

    url = reverse("intelligence-execute")
    response = client.post(
        url,
        {"task_description": "Say hello", "input_data": {}},
        format="json",
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["result"]["text"] == "Hello from model"
    assert body["usage"]["total_tokens"] == 15
    assert IntelligenceExecution.objects.filter(
        organisation=org,
        workspace=workspace,
    ).exists()


@pytest.mark.django_db
def test_intelligence_execute_requires_auth(client):
    url = reverse("intelligence-execute")
    response = client.post(url, {"task_description": "hi"}, format="json")
    assert response.status_code in (401, 403)


@pytest.mark.django_db
@patch("core.execution.service.build_adapter")
def test_execution_detail_tenant_scoped(mock_build, api_client_with_key):
    client, org, workspace = api_client_with_key
    adapter = MagicMock()
    adapter.generate_chat.return_value = TextGenerationResult(
        text="ok",
        model_id="test",
        provider_slug="test-provider",
    )
    mock_build.return_value = adapter

    post = client.post(
        reverse("intelligence-execute"),
        {"task_description": "test"},
        format="json",
    )
    execution_id = post.json()["execution_id"]
    detail = client.get(reverse("intelligence-execution-detail", args=[execution_id]))
    assert detail.status_code == 200
    assert detail.json()["execution_id"] == execution_id