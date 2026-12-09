from collections.abc import Sequence

from agent_smith.core.interfaces import Agent, TaskInput
from agent_smith.schemas.output import SolutionOutput


class PipelineAgent:
    def __init__(self, stages: Sequence[Agent]) -> None:
        self._stages = list(stages)

    def run(self, task: TaskInput) -> SolutionOutput:
        pass
