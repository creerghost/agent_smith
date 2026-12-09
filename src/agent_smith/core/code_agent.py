from agent_smith.core.interfaces import AgentState, ExecutionLimits, TaskInput
from agent_smith.extraction.chain import ExtractorChain
from agent_smith.llm.interfaces import LLMProvider
from agent_smith.sandbox.controller import SandboxController
from agent_smith.schemas.output import SolutionOutput, StepMetrics


class CodeAgent:
    def __init__(
        self, llm: LLMProvider, sandbox: SandboxController,
        extractor: ExtractorChain, limits: ExecutionLimits,
    ) -> None:
        self._llm = llm
        self._sandbox = sandbox
        self._extractor = extractor
        self._limits = limits

    def run(self, task: TaskInput) -> SolutionOutput:
        pass

    def step(self, state: AgentState) -> StepMetrics:
        pass
