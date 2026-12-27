from __future__ import annotations

import os

import httpx

from core.interfaces.providers import ChatMessage, TextGenerationResult


class OpenAICompatibleAdapter:
    """Chat completions for Groq, Gemini OpenAI-compat, Ollama, etc."""

    def __init__(self, *, base_url: str, api_key_env: str, provider_slug: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key_env = api_key_env
        self.provider_slug = provider_slug

    def _api_key(self) -> str:
        key = os.environ.get(self.api_key_env, "").strip()
        if not key:
            raise RuntimeError(f"Missing API key environment variable: {self.api_key_env}")
        return key

    def generate_chat(
        self,
        *,
        model_id: str,
        messages: list[ChatMessage],
        max_tokens: int | None = None,
    ) -> TextGenerationResult:
        payload: dict = {
            "model": model_id,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        headers = {
            "Authorization": f"Bearer {self._api_key()}",
            "Content-Type": "application/json",
        }
        url = f"{self.base_url}/chat/completions"
        with httpx.Client(timeout=120.0) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError("Provider returned no choices")
        text = (choices[0].get("message") or {}).get("content") or ""
        usage = data.get("usage") or {}
        return TextGenerationResult(
            text=text,
            model_id=data.get("model") or model_id,
            provider_slug=self.provider_slug,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            total_tokens=usage.get("total_tokens"),
        )