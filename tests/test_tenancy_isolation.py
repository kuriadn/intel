import pytest

from apps.applications.models import APIKey, Application
from apps.organisations.models import Organisation
from apps.workspaces.models import Workspace


@pytest.fixture
def two_tenants(db):
    org_a = Organisation.objects.create(slug="org-a", name="Org A")
    ws_a = Workspace.objects.create(organisation=org_a, slug="main", name="Main")
    app_a = Application.objects.create(
        organisation=org_a,
        slug="app-a",
        name="App A",
        default_workspace=ws_a,
    )
    _, key_a = APIKey.create_key(application=app_a, name="a")

    org_b = Organisation.objects.create(slug="org-b", name="Org B")
    ws_b = Workspace.objects.create(organisation=org_b, slug="main", name="Main")
    app_b = Application.objects.create(
        organisation=org_b,
        slug="app-b",
        name="App B",
        default_workspace=ws_b,
    )
    _, key_b = APIKey.create_key(application=app_b, name="b")

    return key_a, key_b, org_a, org_b


@pytest.mark.django_db
def test_api_key_resolves_correct_org(two_tenants):
    key_a, key_b, org_a, org_b = two_tenants
    from apps.identity_integration.backends.stub import StubIdentityBackend

    backend = StubIdentityBackend()
    id_a = backend.authenticate_service_api_key(key_a)
    id_b = backend.authenticate_service_api_key(key_b)

    assert id_a is not None and id_b is not None
    assert id_a.organisation_id == org_a.slug
    assert id_b.organisation_id == org_b.slug
    assert id_a.organisation_id != id_b.organisation_id