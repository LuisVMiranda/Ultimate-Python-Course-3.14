from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReviewDecision:
    decision_id: str
    summary: str
    owner: str
    evidence: str


SECRET_PATTERNS = [
    re.compile(r"(?i)(token|secret|password|api_key)=\S+"),
    re.compile(r"(?i)bearer\s+[a-z0-9._-]+"),
]


def redact(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    return redacted[:800] + ("...[TRUNCATED]" if len(redacted) > 800 else "")


def render_decision_report(app_name: str, decisions: list[ReviewDecision]) -> str:
    if not app_name.strip():
        raise ValueError("app name is required")
    lines = [f"# Threat Model Decisions: {app_name}", "", "## Decisions", ""]
    for decision in decisions:
        if not decision.owner.strip():
            raise ValueError(f"{decision.decision_id} is missing an owner")
        lines.append(f"- `{decision.decision_id}` **{redact(decision.summary)}**")
        lines.append(f"  - Owner: {decision.owner}")
        lines.append(f"  - Evidence: {redact(decision.evidence)}")
    return "\n".join(lines) + "\n"


def write_decision_files(app_name: str, decisions: list[ReviewDecision], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "app_name": redact(app_name),
        "decisions": [
            {
                "decision_id": item.decision_id,
                "summary": redact(item.summary),
                "owner": item.owner,
                "evidence": redact(item.evidence),
            }
            for item in decisions
        ],
    }
    (output_dir / "threat-model-decisions.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    (output_dir / "threat-model-decisions.md").write_text(render_decision_report(app_name, decisions), encoding="utf-8")


if __name__ == "__main__":
    sample = [
        ReviewDecision(
            "D1",
            "Use generic reset-token errors for public responses.",
            "web team",
            "Reviewed login design. Example secret=abc123 must not appear in reports.",
        )
    ]
    print(render_decision_report("Training Notes App", sample))
