import importlib

import pytest

PUBLIC_PACKAGES = [
    "agent_smith",
    "agent_smith.core",
    "agent_smith.docker",
    "agent_smith.extraction",
    "agent_smith.llm",
    "agent_smith.mcp",
    "agent_smith.mcp.servers",
    "agent_smith.prompts",
    "agent_smith.sandbox",
    "agent_smith.schemas",
]


@pytest.mark.parametrize("package_name", PUBLIC_PACKAGES)
def test_public_package_exports(package_name: str) -> None:
    module = importlib.import_module(package_name)
    exports = getattr(module, "__all__", None)
    assert isinstance(exports, list) and exports
    for symbol in exports:
        assert hasattr(module, symbol)


def test_internal_modules_not_exposed_in_all() -> None:
    sandbox = importlib.import_module("agent_smith.sandbox")
    core = importlib.import_module("agent_smith.core")
    for hidden in ("IPCMessage", "SandboxWorker", "SandboxCLI"):
        assert hidden not in sandbox.__all__
    for hidden in ("BudgetGuard", "ObservationCompactor", "run_mbpp_cli"):
        assert hidden not in core.__all__
