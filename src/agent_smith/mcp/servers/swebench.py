from agent_smith.docker.interfaces import ContainerRuntime


class SWEBenchServer:
    def __init__(self, container: ContainerRuntime) -> None:
        self._container = container

    def read_file(
        self, filepath: str, start_line: int = 1, end_line: int | None = None
    ) -> str:
        pass

    def edit_file(self, filepath: str, old_str: str, new_str: str) -> str:
        pass

    def list_files(self, directory: str, pattern: str = "*") -> str:
        pass

    def search_code(self, pattern: str, file_pattern: str = "*") -> str:
        pass

    def search_function_or_class_definition_in_code(self, name: str) -> str:
        pass

    def find_references(self, name: str, filepath: str, line: int) -> str:
        pass

    def run_tests(self) -> str:
        pass

    def get_patch(self) -> str:
        pass

    def run_command(self, command: str, workdir: str = "/testbed") -> str:
        pass
