from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolkitConfig:
    environment: str
    service_name: str
    timeout_seconds: int
    max_resources: int


def load_config(path: Path) -> ToolkitConfig:
    payload = json.loads(path.read_text(encoding="utf-8"))
    config = ToolkitConfig(
        environment=str(payload.get("environment", "")),
        service_name=str(payload.get("service_name", "")),
        timeout_seconds=int(payload.get("timeout_seconds", 0)),
        max_resources=int(payload.get("max_resources", 0)),
    )
    errors = validate_config(config)
    if errors:
        raise ValueError("; ".join(errors))
    return config


def validate_config(config: ToolkitConfig) -> list[str]:
    errors: list[str] = []
    if config.environment not in {"dev", "staging", "prod-preview"}:
        errors.append("unknown environment")
    if not config.service_name.replace("-", "").isalnum():
        errors.append("service name must use letters, numbers, and hyphens")
    if config.timeout_seconds < 1 or config.timeout_seconds > 120:
        errors.append("timeout must be between 1 and 120 seconds")
    if config.max_resources < 1 or config.max_resources > 500:
        errors.append("max_resources must be between 1 and 500")
    return errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cloud-ops-toolkit",
        description="Review local cloud operations fixtures and write reports.",
        suggest_on_error=True,
    )
    parser.add_argument("command", choices=["check-config"])
    parser.add_argument("--config", required=True, help="Path to local JSON config.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "check-config":
        config = load_config(Path(args.config))
        print(f"config ok: {config.service_name} in {config.environment}")
        return 0
    raise ValueError(f"unsupported command: {args.command}")


if __name__ == "__main__":
    sample_dir = Path(".verification-temp/month12-lesson02")
    sample_dir.mkdir(parents=True, exist_ok=True)
    sample_config = sample_dir / "config.json"
    sample_config.write_text(
        json.dumps({
            "environment": "staging",
            "service_name": "orders-api",
            "timeout_seconds": 30,
            "max_resources": 100,
        }),
        encoding="utf-8",
    )
    raise SystemExit(main(["check-config", "--config", str(sample_config)]))