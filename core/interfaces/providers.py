from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class TextGenerationResult:
    text: str
    model_id: str
    provider_slug: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None


class TextProviderAdapter(Protocol):
  def generate_chat(
      self,
      *,
      model_id: str,
      messages: list[ChatMessage],
      max_tokens: int | None = None,
  ) -> TextGenerationResult: ...