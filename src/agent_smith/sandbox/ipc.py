from dataclasses import dataclass
from typing import Any, BinaryIO


@dataclass(frozen=True)
class IPCMessage:
    type: str
    payload: dict[str, Any]


def write_frame(stream: BinaryIO, message: IPCMessage) -> None:
    pass


def read_frame(stream: BinaryIO) -> IPCMessage:
    pass
