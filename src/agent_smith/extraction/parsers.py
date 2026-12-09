from agent_smith.extraction.interfaces import ExtractionResult


class PythonBlockExtractor:
    def extract(self, text: str) -> ExtractionResult | None:
        pass


class XmlToolExtractor:
    def extract(self, text: str) -> ExtractionResult | None:
        pass


class JsonToolExtractor:
    def extract(self, text: str) -> ExtractionResult | None:
        pass


class ReActExtractor:
    def extract(self, text: str) -> ExtractionResult | None:
        pass
