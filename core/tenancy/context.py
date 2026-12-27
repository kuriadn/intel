from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass

from core.interfaces.identity import ResolvedIdentity


@dataclass(frozen=True)
class TenantContext:
    identity: ResolvedIdentity
    organisation_pk: int
    workspace_pk: int
    application_pk: int | None = None


_tenant_context: ContextVar[TenantContext | None] = ContextVar("tenant_context", default=None)


def set_tenant_context(ctx: TenantContext | None) -> None:
    _tenant_context.set(ctx)


def get_tenant_context() -> TenantContext | None:
    return _tenant_context.get()