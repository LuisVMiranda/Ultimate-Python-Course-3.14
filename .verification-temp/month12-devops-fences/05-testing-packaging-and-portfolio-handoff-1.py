from __future__ import annotations

import argparse
import json
import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectHandoff:
    name: str
    scope: str
    run_command: str
    evidence_files: tuple[str, ...]
    limitations: tuple[str, ...]


def render_handoff(handoff: ProjectHandoff) -> str:
    lines = [
        f"# {handoff.name}",
        "",
        "## Scope",
        handoff.scope,
        "",
        "## Run",
        f"`{handoff.run_command}`",
        "",
        "## Evidence Files",
    ]
    lines.extend(f"- `{name}`" for name in handoff.evidence_files)
    lines.extend(["", "## Limitations"])
    lines.extend(f"- {item}" for item in handoff.limitations)
    lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="portfolio-handoff", suggest_on_error=True)
    parser.add_argument("--output", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    handoff = ProjectHandoff(
        name="Cloud Operations Toolkit",
        scope="Local-fixture DevOps capstone for reports, redaction, bundles, and tests.",
        run_command="python -m cloud_ops_toolkit run --input fixtures --output .generated",
        evidence_files=("cloud-ops-report.md", "cloud-ops-report.json", "cloud-ops-evidence.zip"),
        limitations=("Does not connect to live cloud accounts.", "Does not mutate infrastructure."),
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_handoff(handoff), encoding="utf-8")
    return 0


class HandoffTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/month12-lesson05")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True)

    def test_handoff_names_scope_and_limitations(self) -> None:
        handoff = ProjectHandoff(
            name="Cloud Operations Toolkit",
            scope="Local-fixture only.",
            run_command="python -m cloud_ops_toolkit run",
            evidence_files=("cloud-ops-report.md",),
            limitations=("No live cloud access.",),
        )
        text = render_handoff(handoff)
        self.assertIn("Local-fixture only.", text)
        self.assertIn("No live cloud access.", text)

    def test_cli_writes_handoff_file(self) -> None:
        output = self.base / "HANDOFF.md"
        exit_code = main(["--output", str(output)])
        self.assertEqual(exit_code, 0)
        payload = output.read_text(encoding="utf-8")
        self.assertIn("Cloud Operations Toolkit", payload)
        self.assertIn("Does not mutate infrastructure.", payload)


if __name__ == "__main__":
    unittest.main()