from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


TOKEN_RE = re.compile(r"(?i)(token|api[_-]?key)\s*[:=]\s*([a-z0-9._-]{8,})")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


@dataclass(frozen=True)
class AuthFixture:
    username: str
    email: str
    event: str
    source_ip: str
    note: str


def make_auth_fixtures() -> list[AuthFixture]:
    return [
        AuthFixture("learner", "learner@example.test", "login_failed", "203.0.113.10", "token=demo-token-000000"),
        AuthFixture("analyst", "analyst@example.test", "login_ok", "203.0.113.11", "routine lab event"),
    ]


def redact_text(text: str) -> str:
    redacted = TOKEN_RE.sub(lambda match: f"{match.group(1)}=[TOKEN]", text)
    return EMAIL_RE.sub("[EMAIL]", redacted)


def write_fixture_file(path: Path) -> None:
    rows = [asdict(item) for item in make_auth_fixtures()]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    output = Path.cwd() / ".verification-temp" / "month11-fixtures" / "auth-events.json"
    write_fixture_file(output)
    preview = redact_text(output.read_text(encoding="utf-8"))
    print(preview)