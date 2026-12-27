from __future__ import annotations

from django.db.models import Q
from django.utils import timezone

from apps.applications.models import APIKey
from core.interfaces.identity import ResolvedIdentity


class StubIdentityBackend:
    """M1-lite: API keys in the local database until Fayvad Identity is wired."""

    def authenticate_service_api_key(self, raw_key: str) -> ResolvedIdentity | None:
        if not raw_key or not raw_key.startswith("fi_"):
            return None
        prefix = raw_key[3:11]
        now = timezone.now()
        api_key = (
            APIKey.objects.select_related(
                "application",
                "application__organisation",
                "application__default_workspace",
            )
            .filter(
                prefix=prefix,
                is_active=True,
                application__is_active=True,
                application__organisation__is_active=True,
            )
            .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
            .first()
        )
        if api_key is None or not api_key.verify(raw_key):
            return None

        app = api_key.application
        org = app.organisation
        workspace = app.default_workspace

        APIKey.objects.filter(pk=api_key.pk).update(last_used_at=now)

        return ResolvedIdentity(
            subject_type="service",
            subject_id=str(app.pk),
            organisation_id=org.slug,
            workspace_id=workspace.slug,
            roles=tuple(api_key.roles),
            entitlements=(),
            application_id=str(app.pk),
        )