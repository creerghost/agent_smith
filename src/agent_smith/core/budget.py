from agent_smith.core.interfaces import AgentState, ExecutionLimits


class BudgetGuard:
    def __init__(self, limits: ExecutionLimits) -> None:
        self._limits = limits

    def check(self, state: AgentState, elapsed_seconds: float) -> str | None:
        pass


class ObservationCompactor:
    def __init__(
        self, max_output_chars: int = 4000, keep_recent_steps: int = 4
    ) -> None:
        self._max_output_chars = max_output_chars
        self._keep_recent_steps = keep_recent_steps

    def truncate_output(self, text: str) -> str:
        pass

    def compact_messages(
        self, messages: list[dict[str, str]]
    ) -> list[dict[str, str]]:
        pass
