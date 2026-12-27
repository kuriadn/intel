import hashlib
import secrets

from django.db import models

from apps.organisations.models import Organisation
from apps.workspaces.models import Workspace


class Application(models.Model):
    """Registered consuming application (service identity)."""

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    default_workspace = models.ForeignKey(
        Workspace,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    slug = models.SlugField(max_length=64)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organisation", "slug"],
                name="applications_unique_slug_per_org",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class APIKey(models.Model):
    """Hashed credential for application API access."""

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="api_keys",
    )
    name = models.CharField(max_length=128)
    prefix = models.CharField(max_length=16, db_index=True)
    key_hash = models.CharField(max_length=64)
    roles = models.JSONField(default=list, help_text="Role slugs, e.g. developer, analyst")
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "API key"
        verbose_name_plural = "API keys"

    @staticmethod
    def generate_secret() -> str:
        return secrets.token_urlsafe(32)

    @staticmethod
    def hash_secret(raw_key: str) -> str:
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    @classmethod
    def create_key(
        cls,
        *,
        application: Application,
        name: str,
        roles: list[str] | None = None,
    ) -> tuple["APIKey", str]:
        raw = cls.generate_secret()
        full_key = f"fi_{raw}"
        prefix = raw[:8]
        instance = cls.objects.create(
            application=application,
            name=name,
            prefix=prefix,
            key_hash=cls.hash_secret(full_key),
            roles=roles or ["developer"],
        )
        return instance, full_key

    def verify(self, presented: str) -> bool:
        if not presented.startswith("fi_"):
            return False
        if presented[3:11] != self.prefix:
            return False
        return self.key_hash == self.hash_secret(presented)