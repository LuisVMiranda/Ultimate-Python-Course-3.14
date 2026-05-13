from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


TOKEN_RE = re.compile(r"(?i)(token|api[_-]?key|authorization)\s*[:=]\s*['\"]?([a-z0-9._\-]{12,})")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PRIVATE_IP_RE = re.compile(r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[0-1]))(?:\.\d{1,3}){2}\b")


@dataclass(frozen=True)
class HandoffNote:
    incident_id: str
    audience: str
    summary: str
    next_step: str


def redact_text(text: str) -> str:
    redacted = TOKEN_RE.sub(lambda match: f"{match.group(1)}=[TOKEN]", text)
    redacted = EMAIL_RE.sub("[EMAIL]", redacted)
    redacted = PRIVATE_IP_RE.sub("[PRIVATE-IP]", redacted)
    return redacted[:500]


def write_handoff(note: HandoffNote, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_note = HandoffNote(
        incident_id=note.incident_id,
        audience=note.audience,
        summary=redact_text(note.summary),
        next_step=redact_text(note.next_step),
    )
    json_path = output_dir / "handoff.json"
    md_path = output_dir / "handoff.md"
    json_path.write_text(json.dumps(asdict(safe_note), indent=2), encoding="utf-8")
    md_path.write_text(
        "\n".join(
            [
                f"# Handoff Report: {safe_note.incident_id}",
                "",
                f"- Audience: {safe_note.audience}",
                f"- Summary: {safe_note.summary}",
                f"- Next step: {safe_note.next_step}",
            ]
        ),
        encoding="utf-8",
    )
    return json_path, md_path


def main() -> None:
    output = Path.cwd() / ".verification-temp" / "month10-lesson05"
    note = HandoffNote(
        incident_id="IR-2026-0142",
        audience="security-oncall",
        summary="alice@example.com saw token=abc123456789xyz from 10.2.3.4",
        next_step="Owner review for affected account and token rotation.",
    )
    paths = write_handoff(note, output)
    print([str(path.name) for path in paths])


if __name__ == "__main__":
    main()