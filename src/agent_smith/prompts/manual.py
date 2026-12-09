from collections.abc import Sequence

from agent_smith.mcp.interfaces import PromptSchema, ResourceSchema, ToolSchema


def build_sandbox_manual(
    tools: Sequence[ToolSchema], resources: Sequence[ResourceSchema] = (),
    prompts: Sequence[PromptSchema] = (),
) -> str:
    pass
