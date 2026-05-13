from dataclasses import dataclass
from pathlib import Path
import argparse
import json


@dataclass(frozen=True)
class ReleaseStage:
    name: str
    evidence: str
    complete: bool
    blocks_publish: bool


STAGES = (
    ReleaseStage("build", "wheel and source distribution recorded", True, True),
    ReleaseStage("test", "unit and CLI checks passed", True, True),
    ReleaseStage("inspect", "artifact contents reviewed", True, True),
    ReleaseStage("dry-run", "local checklist generated", True, True),
    ReleaseStage("rehearsal", "TestPyPI plan documented, no upload performed", False, False),
    ReleaseStage("approval", "release owner has not approved yet", False, True),
    ReleaseStage("publish", "production upload intentionally not attempted", False, True),
)


def build_workflow_report(stages: tuple[ReleaseStage, ...]) -> dict[str, object]:
    blocking_gaps = [
        stage.name
        for stage in stages
        if stage.blocks_publish and not stage.complete
    ]
    return {
        "workflow": [
            {
                "stage": stage.name,
                "evidence": stage.evidence,
                "complete": stage.complete,
                "blocks_publish": stage.blocks_publish,
            }
            for stage in stages
        ],
        "ready_for_real_publish": not blocking_gaps,
        "blocking_gaps": blocking_gaps,
        "local_only": True,
    }


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local publish workflow report.")
    parser.add_argument("--output", default="generated/month10-workflow-mental-model/report.json")
    args = parser.parse_args()

    report = build_workflow_report(STAGES)
    output_path = Path(args.output)
    write_report(output_path, report)
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())