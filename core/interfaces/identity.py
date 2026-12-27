from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ResolvedIdentity:
    """Normalised identity context for authorisation and tenancy."""

    subject_type: str  # user | service
    subject_id: str
    organisation_id: str
    workspace_id: str
    roles: tuple[str, ...] = field(default_factory=tuple)
    entitlements: tuple[str, ...] = field(default_factory=tuple)
    application_id: str | None = None


class IdentityBackend(Protocol):
    """Port for Fayvad Identity (or dev stub).

    Implementations must not trust client-supplied organisation ids alone.
    """

    def authenticate_service_api_key(self, raw_key: str) -> ResolvedIdentity | None:
        """Resolve a service API key to identity context."""
        ...