from agent_smith.docker.interfaces import ContainerRuntime
from agent_smith.sandbox.interfaces import WorkerHandle
from agent_smith.schemas.sandbox import SandboxConfig


class LocalSubprocessLauncher:
    def start(
        self, config: SandboxConfig, tool_names: list[str]
    ) -> WorkerHandle:
        pass

    def kill(self, handle: WorkerHandle) -> None:
        pass


class DockerWorkerLauncher:
    def __init__(self, container: ContainerRuntime) -> None:
        self._container = container

    def start(
        self, config: SandboxConfig, tool_names: list[str]
    ) -> WorkerHandle:
        pass

    def kill(self, handle: WorkerHandle) -> None:
        pass
