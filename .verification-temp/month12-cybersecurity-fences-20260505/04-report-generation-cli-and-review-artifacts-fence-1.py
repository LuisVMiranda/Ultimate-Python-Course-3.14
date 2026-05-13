from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    finding_id: str
    severity: str
    message: str
    evidence_path: str


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("report path must stay inside approved root")
    return resolved_candidate


def write_review_artifacts(report_root: Path, project_id: str, findings: list[Finding]) -> tuple[Path, Path]:
    output_dir = ensure_inside(report_root, report_root / project_id)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "review-report.json"
    md_path = output_dir / "review-report.md"
    payload = {
        "project_id": project_id,
        "finding_count": len(findings),
        "findings": [asdict(item) for item in findings],
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        f"# Defensive Review Report: {project_id}",
        "",
        f"- Findings: {len(findings)}",
        "- Scope: local fictional fixtures only",
        "",
    ]
    for item in findings:
        lines.extend(
            [
                f"## {item.finding_id}: {item.severity.upper()}",
                "",
                f"- Message: {item.message}",
                f"- Evidence path: `{item.evidence_path}`",
                "",
            ]
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Write a local defensive review report.",
        suggest_on_error=True,
    )
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--report-root", type=Path, required=True)
    return parser


def run_cli(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    findings = [
        Finding("FND-001", "review", "Secret-like text was redacted before reporting.", "fixtures/sample.log")
    ]
    json_path, md_path = write_review_artifacts(args.report_root, args.project_id, findings)
    print(f"wrote {json_path.name} and {md_path.name}")
    return 0


if __name__ == "__main__":
    demo_root = Path.cwd() / ".verification-temp" / "month12-report-demo" / "reports"
    raise SystemExit(run_cli(["--project-id", "CAP-SEC-1201", "--report-root", str(demo_root)]))