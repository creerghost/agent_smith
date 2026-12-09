from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ExtractionResult:
    code: str
    format_used: str
    warnings: list[str] = field(default_factory=list)

    @property
    def has_code(self) -> bool:
        return bool(self.code.strip())


class CodeExtractor(Protocol):
    def extract(self, text: str) -> ExtractionResult | None:
        ...
