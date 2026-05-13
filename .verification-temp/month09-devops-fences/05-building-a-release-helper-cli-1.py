import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class CliPlan:
    service: str
    version: str
    environment: str
    mode: str


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="release-helper",
        description="Create a reviewable release plan before deployment.",
    )
    parser.add_argument("--service", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--environment", choices=["dev", "staging", "production"], required=True)
    parser.add_argument("--mode", choices=["plan", "apply"], default="plan")
    return parser


def parse_plan(argv: list[str]) -> CliPlan:
    args = build_parser().parse_args(argv)
    return CliPlan(
        service=args.service,
        version=args.version,
        environment=args.environment,
        mode=args.mode,
    )


plan = parse_plan([
    "--service", "orders-api",
    "--version", "2026.05.04",
    "--environment", "staging",
])

print(plan)