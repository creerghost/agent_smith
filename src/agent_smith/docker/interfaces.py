from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ExecResult:
    stdout: str
    stderr: str
    exit_code: int


class ContainerRuntime(Protocol):
    @property
    def container_id(self) -> str:
        ...

    def start(
        self, *, network_none: bool = True, memory_mb: int | None = None
    ) -> str:
        ...

    def exec(
        self, command: list[str], *, workdir: str = "/testbed",
        timeout: int = 120,
    ) -> ExecResult:
        ...

    def copy_in(self, host_path: str, container_path: str) -> None:
        ...

    def cleanup(self) -> None:
        ...
