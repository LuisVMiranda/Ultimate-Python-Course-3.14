from __future__ import annotations

import argparse
import unittest
from dataclasses import dataclass
from pathlib import Path


SEVERITIES = {"sev1", "sev2", "sev3", "sev4"}


@dataclass(frozen=True)
class CollectorRequest:
    incident_id: str
    severity: str
    input_dir: Path
    output_dir: Path
    max_bytes: int


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="triage-collector",
        description="Collect a bounded, redacted incident evidence bundle.",
        suggest_on_error=True,
    )
    parser.add_argument("--incident-id", required=True)
    parser.add_argument("--severity", choices=sorted(SEVERITIES), required=True)
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--max-bytes", type=int, default=65536)
    return parser


def request_from_args(argv: list[str]) -> CollectorRequest:
    args = build_parser().parse_args(argv)
    return CollectorRequest(
        incident_id=args.incident_id,
        severity=args.severity,
        input_dir=Path(args.input_dir),
        output_dir=Path(args.output_dir),
        max_bytes=args.max_bytes,
    )


def validate_request(request: CollectorRequest) -> list[str]:
    errors: list[str] = []
    if not request.incident_id.startswith("INC-"):
        errors.append("incident-id must start with INC-")
    if request.severity not in SEVERITIES:
        errors.append("severity is not supported")
    if request.max_bytes < 1024:
        errors.append("max-bytes must be at least 1024")
    if request.input_dir.resolve() == request.output_dir.resolve():
        errors.append("input-dir and output-dir must be different")
    if request.output_dir.resolve() in request.input_dir.resolve().parents:
        errors.append("output-dir must not be inside input-dir")
    return errors


def run_cli(argv: list[str]) -> int:
    request = request_from_args(argv)
    errors = validate_request(request)
    if errors:
        return 2
    return 0


class CollectorCliTests(unittest.TestCase):
    def test_valid_request_passes(self) -> None:
        exit_code = run_cli(
            [
                "--incident-id", "INC-2026-0504",
                "--severity", "sev2",
                "--input-dir", ".verification-temp/month10-cli/input",
                "--output-dir", ".verification-temp/month10-cli/output",
            ]
        )
        self.assertEqual(exit_code, 0)

    def test_rejects_same_input_and_output(self) -> None:
        request = CollectorRequest(
            incident_id="INC-2026-0504",
            severity="sev3",
            input_dir=Path(".verification-temp/month10-cli/same"),
            output_dir=Path(".verification-temp/month10-cli/same"),
            max_bytes=4096,
        )
        self.assertIn("input-dir and output-dir must be different", validate_request(request))

    def test_rejects_tiny_size_limit(self) -> None:
        request = CollectorRequest(
            incident_id="INC-2026-0504",
            severity="sev3",
            input_dir=Path("input"),
            output_dir=Path("output"),
            max_bytes=10,
        )
        self.assertIn("max-bytes must be at least 1024", validate_request(request))


if __name__ == "__main__":
    unittest.main()
