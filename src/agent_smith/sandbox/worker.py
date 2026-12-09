from typing import Any


class SandboxWorker:
    def __init__(self, config: dict[str, Any], tool_names: list[str]) -> None:
        self._config = config
        self._tool_names = tool_names
        self._namespace: dict[str, Any] = {}

    def install_security_guards(self) -> None:
        pass

    def execute_code(self, code: str) -> dict[str, Any]:
        pass

    def run_forever(self) -> None:
        pass
