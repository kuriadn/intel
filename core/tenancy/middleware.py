from collections.abc import Callable

from django.http import HttpRequest, HttpResponse


class TenantContextMiddleware:
    """Clears tenant context after each request."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        from core.tenancy.context import set_tenant_context

        set_tenant_context(None)
        try:
            return self.get_response(request)
        finally:
            set_tenant_context(None)