import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sandbox")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--mcp-stdio", type=str, default=None)
    group.add_argument("--mcp-server", type=str, default=None)
    parser.add_argument("config", nargs="?", default=None)
    return parser


class SandboxCLI:
    def run(self, argv: list[str] | None = None) -> int:
        build_parser().parse_args(argv)
        return 0


def main(argv: list[str] | None = None) -> int:
    return SandboxCLI().run(argv)
