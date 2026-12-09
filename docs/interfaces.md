# Core Python Interfaces (`Protocol` & Data Contracts)

Reference signatures for all module seams in `src/agent_smith/` (Python 3.10, `mypy --strict` compatible).

---

## 1. Agent Orchestration (`src/agent_smith/core/interfaces.py`)

```python
from dataclasses import dataclass, field
from typing import Protocol, Union

from agent_smith.schemas.output import SolutionOutput, StepMetrics
from agent_smith.schemas.tasks import MBPPTaskInput, SWEBenchTaskInput

TaskInput = Union[MBPPTaskInput, SWEBenchTaskInput]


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
    """Unified interface for both single-agent (CodeAgent) and multi-agent (PipelineAgent)."""

    def run(self, task: TaskInput) -> SolutionOutput: ...
```

---

## 2. LLM Provider & Key Rotation (`src/agent_smith/llm/interfaces.py`)

```python
from dataclasses import dataclass
from typing import Protocol, Sequence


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
    def acquire(self) -> str: ...
    def mark_rate_limited(self, key: str, retry_after_seconds: float) -> None: ...


class LLMProvider(Protocol):
    @property
    def model_name(self) -> str: ...

    @property
    def api_url(self) -> str: ...

    def generate(
        self,
        messages: Sequence[dict[str, str]],
        *,
        stop_sequences: Sequence[str] = (),
        max_tokens: int | None = None,
        temperature: float = 0.0,
    ) -> LLMResponse: ...
```

---

## 3. Code Extraction (`src/agent_smith/extraction/interfaces.py`)

```python
from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ExtractionResult:
    code: str
    format_used: str  # "python" | "xml" | "json" | "react" | "none"
    warnings: list[str] = field(default_factory=list)

    @property
    def has_code(self) -> bool:
        return bool(self.code.strip())


class CodeExtractor(Protocol):
    """Strategy interface for extracting executable Python from raw LLM output."""

    def extract(self, text: str) -> ExtractionResult | None: ...
```

---

## 4. Sandbox Worker Launcher & Execution (`src/agent_smith/sandbox/interfaces.py`)

```python
from dataclasses import dataclass
from typing import BinaryIO, Protocol

from agent_smith.schemas.sandbox import SandboxConfig


@dataclass
class WorkerHandle:
    pid: int
    ipc_read: BinaryIO
    ipc_write: BinaryIO


@dataclass(frozen=True)
class ExecutionResult:
    stdout: str = ""
    stderr: str = ""
    error: str | None = None
    timed_out: bool = False
    is_final: bool = False
    final_answer: str | None = None


class WorkerLauncher(Protocol):
    """Seam between local subprocess isolation (MBPP/exam_sandbox) and Docker isolation (SWE-bench)."""

    def start(self, config: SandboxConfig, tool_names: list[str]) -> WorkerHandle: ...
    def kill(self, handle: WorkerHandle) -> None: ...
```

---

## 5. MCP Client (`src/agent_smith/mcp/interfaces.py`)

```python
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class ToolSchema:
    name: str
    description: str
    input_schema: dict[str, Any]


@dataclass(frozen=True)
class ResourceSchema:
    uri: str
    name: str
    description: str = ""


@dataclass(frozen=True)
class PromptSchema:
    name: str
    description: str = ""


class MCPClient(Protocol):
    async def connect_stdio(self, command: str) -> None: ...
    async def connect_http(self, url: str) -> None: ...
    async def list_tools(self) -> list[ToolSchema]: ...
    async def list_resources(self) -> list[ResourceSchema]: ...
    async def list_prompts(self) -> list[PromptSchema]: ...
    async def call_tool(self, name: str, arguments: dict[str, Any]) -> str: ...
    async def close(self) -> None: ...
```

---

## 6. Docker Container Runtime (`src/agent_smith/docker/interfaces.py`)

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ExecResult:
    stdout: str
    stderr: str
    exit_code: int


class ContainerRuntime(Protocol):
    @property
    def container_id(self) -> str: ...

    def start(self, *, network_none: bool = True, memory_mb: int | None = None) -> str: ...
    def exec(
        self,
        command: list[str],
        *,
        workdir: str = "/testbed",
        timeout: int = 120,
    ) -> ExecResult: ...
    def copy_in(self, host_path: str, container_path: str) -> None: ...
    def cleanup(self) -> None: ...
```

See also: [Project Structure](project-structure.md) · [System Architecture](architecture.md) · [UML Class Diagram](uml.md)
