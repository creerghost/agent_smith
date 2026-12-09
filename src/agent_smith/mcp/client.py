from typing import Any

from agent_smith.mcp.interfaces import PromptSchema, ResourceSchema, ToolSchema


class MCPClientAdapter:
    async def connect_stdio(self, command: str) -> None:
        pass

    async def connect_http(self, url: str) -> None:
        pass

    async def list_tools(self) -> list[ToolSchema]:
        pass

    async def list_resources(self) -> list[ResourceSchema]:
        pass

    async def list_prompts(self) -> list[PromptSchema]:
        pass

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> str:
        pass

    async def close(self) -> None:
        pass
