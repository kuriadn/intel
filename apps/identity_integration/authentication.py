from __future__ import annotations

from dataclasses import dataclass

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request

from apps.identity_integration.backends.loader import get_identity_backend
from core.tenancy.context import TenantContext, set_tenant_context


@dataclass
class ServicePrincipal:
    identity: object

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False


def _resolve_principal(request: Request) -> ServicePrincipal | None:
    header = request.META.get("HTTP_AUTHORIZATION", "")
    if not header.startswith("Bearer "):
        return None
    raw_key = header[7:].strip()
    identity = get_identity_backend().authenticate_service_api_key(raw_key)
    if identity is None:
        raise AuthenticationFailed("Invalid API key.")

    from apps.applications.models import Application
    from apps.organisations.models import Organisation
    from apps.workspaces.models import Workspace

    org = Organisation.objects.get(slug=identity.organisation_id, is_active=True)
    workspace = Workspace.objects.get(
        organisation=org,
        slug=identity.workspace_id,
        is_active=True,
    )
    application = None
    if identity.application_id:
        application = Application.objects.get(pk=identity.application_id, organisation=org)

    set_tenant_context(
        TenantContext(
            identity=identity,
            organisation_pk=org.pk,
            workspace_pk=workspace.pk,
            application_pk=application.pk if application else None,
        )
    )
    return ServicePrincipal(identity=identity)


class ServiceAPIKeyAuthentication(BaseAuthentication):
    def authenticate(self, request: Request):
        if not request.META.get("HTTP_AUTHORIZATION", "").startswith("Bearer "):
            return None
        principal = _resolve_principal(request)
        return (principal, None)