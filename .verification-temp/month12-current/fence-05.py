from dataclasses import dataclass, asdict
import json
from pathlib import Path


@dataclass(frozen=True)
class EvaluationSummary:
    total_cases: int
    passed_cases: int
    failed_cases: int


@dataclass(frozen=True)
class MonitoringSummary:
    requests_seen: int
    refusals: int
    redactions: int
    raw_text_stored: bool


@dataclass(frozen=True)
class HandoffReport:
    project_name: str
    demo_command: str
    evaluation: EvaluationSummary
    monitoring: MonitoringSummary
    known_limits: list[str]
    next_steps: list[str]


def build_handoff_report() -> HandoffReport:
    return HandoffReport(
        project_name="Support Knowledge Assistant",
        demo_command="uv run --python 3.14 python app.py",
        evaluation=EvaluationSummary(total_cases=8, passed_cases=8, failed_cases=0),
        monitoring=MonitoringSummary(
            requests_seen=8,
            refusals=2,
            redactions=3,
            raw_text_stored=False,
        ),
        known_limits=[
            "keyword retrieval is a learning baseline, not semantic search",
            "fake assistant is deterministic and does not measure real model variance",
            "redaction handles simple patterns only",
        ],
        next_steps=[
            "add semantic retrieval behind the same retriever boundary",
            "expand evaluation cases with real approved help articles",
            "review privacy rules before using real user text",
        ],
    )


def write_report(report: HandoffReport, path: Path) -> None:
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")


if __name__ == "__main__":
    output_path = Path("capstone-handoff-example.json")
    write_report(build_handoff_report(), output_path)
    print(output_path.read_text(encoding="utf-8"))
    output_path.unlink()
