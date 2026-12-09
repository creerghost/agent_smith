from collections.abc import Sequence

from agent_smith.llm.interfaces import KeyPool, LLMResponse


class OpenAICompatClient:
    def __init__(
        self, provider_url: str, model_name: str, key_pool: KeyPool
    ) -> None:
        self._provider_url = provider_url
        self._model_name = model_name
        self._key_pool = key_pool

    @property
    def model_name(self) -> str:
        pass

    @property
    def api_url(self) -> str:
        pass

    def generate(
        self, messages: Sequence[dict[str, str]], *,
        stop_sequences: Sequence[str] = (), max_tokens: int | None = None,
        temperature: float = 0.0,
    ) -> LLMResponse:
        pass
