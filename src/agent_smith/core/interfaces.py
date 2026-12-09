from dataclasses import dataclass, field
from typing import Protocol

from agent_smith.schemas.output import SolutionOutput, StepMetrics
from agent_smith.schemas.tasks import MBPPTaskInput, SWEBenchTaskInput

TaskInput = MBPPTaskInput | SWEBenchTaskInput


@dataclass(frozen=True)
class ExecutionLimits:
    max_iterations: int
    max_input_tokens: int
    max_output_tokens: int
    timeout_seconds: float


@dataclass
class AgentState:
    messages: list[dict[str, str]] = field(default_factory=list)
    steps: list[StepMetrics] = field(default_factory=list)
    total_requests: int = 0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    final_answer: str | None = None
    error: str | None = None


class Agent(Protocol):
    def run(self, task: TaskInput) -> SolutionOutput:
        ...
