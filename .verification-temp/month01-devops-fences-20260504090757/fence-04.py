from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass


MAX_OUTPUT = 200


@dataclass(frozen=True)
class CommandCheck:
    name: str
    status: str
    return_code: int | None
    output_preview: str


def preview(text: str, limit: int = MAX_OUTPUT) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    return clean[:limit] + "...<truncated>"


def run_python_version_check(timeout_seconds: float = 3.0) -> CommandCheck:
    command = [sys.executable, "--version"]
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        return CommandCheck(
            name="python-version",
            status="timeout",
            return_code=None,
            output_preview="<timed out>",
        )

    combined_output = completed.stdout or completed.stderr
    status = "ok" if completed.returncode == 0 else "failed"
    return CommandCheck(
        name="python-version",
        status=status,
        return_code=completed.returncode,
        output_preview=preview(combined_output),
    )


def main() -> None:
    check = run_python_version_check()
    print(f"{check.name}: {check.status} ({check.return_code}) {check.output_preview}")


if __name__ == "__main__":
    main()
