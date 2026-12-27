from apps.providers.models import ModelProvider
from core.interfaces.providers import TextProviderAdapter
from core.providers.openai_compat import OpenAICompatibleAdapter


def build_adapter(provider: ModelProvider) -> TextProviderAdapter:
    if provider.adapter_kind == "openai_compat":
        if not provider.base_url:
            raise RuntimeError(f"Provider {provider.slug} requires base_url")
        return OpenAICompatibleAdapter(
            base_url=provider.base_url,
            api_key_env=provider.api_key_env,
            provider_slug=provider.slug,
        )
    raise RuntimeError(f"Unknown adapter_kind: {provider.adapter_kind}")