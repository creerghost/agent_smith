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
    def start(
        self, config: SandboxConfig, tool_names: list[str]
    ) -> WorkerHandle:
        ...

    def kill(self, handle: WorkerHandle) -> None:
        ...
