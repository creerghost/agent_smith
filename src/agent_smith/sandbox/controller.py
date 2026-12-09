from agent_smith.mcp.interfaces import MCPClient
from agent_smith.sandbox.interfaces import ExecutionResult, WorkerLauncher
from agent_smith.schemas.sandbox import SandboxConfig


class SandboxController:
    def __init__(
        self, config: SandboxConfig, launcher: WorkerLauncher,
        mcp_client: MCPClient | None = None,
    ) -> None:
        self._config = config
        self._launcher = launcher
        self._mcp_client = mcp_client

    def start(self) -> None:
        pass

    def execute(self, code: str) -> ExecutionResult:
        pass

    def build_manual(self) -> str:
        pass

    def close(self) -> None:
        pass
