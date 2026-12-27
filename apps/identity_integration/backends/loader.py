from django.conf import settings
from django.utils.module_loading import import_string

from core.interfaces.identity import IdentityBackend

_backend: IdentityBackend | None = None


def get_identity_backend() -> IdentityBackend:
    global _backend
    if _backend is None:
        _backend = import_string(settings.IDENTITY_BACKEND)()
    return _backend