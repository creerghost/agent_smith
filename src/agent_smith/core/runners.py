import argparse


def build_agent_parser(prog: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=prog)
    parser.add_argument("--task-file", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--model-name", required=True)
    parser.add_argument("--provider-url", required=True)
    return parser


def run_mbpp_cli(argv: list[str] | None = None) -> int:
    build_agent_parser("agent_mbpp").parse_args(argv)
    return 0


def run_swebench_cli(argv: list[str] | None = None) -> int:
    build_agent_parser("agent_swebench").parse_args(argv)
    return 0
