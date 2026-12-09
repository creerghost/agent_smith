from agent_smith.docker.interfaces import ExecResult


class ContainerManager:
    def __init__(self, image: str) -> None:
        self._image = image
        self._container_id = ""

    @property
    def container_id(self) -> str:
        pass

    def start(
        self, *, network_none: bool = True, memory_mb: int | None = None
    ) -> str:
        pass

    def exec(
        self, command: list[str], *, workdir: str = "/testbed",
        timeout: int = 120,
    ) -> ExecResult:
        pass

    def copy_in(self, host_path: str, container_path: str) -> None:
        pass

    def cleanup(self) -> None:
        pass
