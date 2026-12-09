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
    async def connect_stdio(self, command: str) -> None:
        ...

    async def connect_http(self, url: str) -> None:
        ...

    async def list_tools(self) -> list[ToolSchema]:
        ...

    async def list_resources(self) -> list[ResourceSchema]:
        ...

    async def list_prompts(self) -> list[PromptSchema]:
        ...

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> str:
        ...

    async def close(self) -> None:
        ...
