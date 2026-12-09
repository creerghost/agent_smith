from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LLMResponse:
    content: str
    input_tokens: int
    output_tokens: int
    request_time_ms: float
    api_url: str
    model_name: str
    retries: int = 0


class KeyPool(Protocol):
    def acquire(self) -> str:
        ...

    def mark_rate_limited(self, key: str, retry_after_seconds: float) -> None:
        ...


class LLMProvider(Protocol):
    @property
    def model_name(self) -> str:
        ...

    @property
    def api_url(self) -> str:
        ...

    def generate(
        self, messages: Sequence[dict[str, str]], *,
        stop_sequences: Sequence[str] = (), max_tokens: int | None = None,
        temperature: float = 0.0,
    ) -> LLMResponse:
        ...
