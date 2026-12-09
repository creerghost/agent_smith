from collections.abc import Sequence

from agent_smith.extraction.interfaces import CodeExtractor, ExtractionResult


class ExtractorChain:
    def __init__(self, extractors: Sequence[CodeExtractor]) -> None:
        self._extractors = list(extractors)

    def extract(self, text: str) -> ExtractionResult:
        pass
