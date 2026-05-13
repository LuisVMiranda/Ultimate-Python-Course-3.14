from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class GateStep:
    name: str
    command: list[str]


@dataclass(frozen=True)
class GateResult:
    name: str
    returncode: int
    output: str


def run_gate_step(step: GateStep, cwd: Path) -> GateResult:
    completed = subprocess.run(
        step.command,
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
    )
    combined_output = "\n".join(
        part.strip() for part in [completed.stdout, completed.stderr] if part.strip()
    )
    return GateResult(
        name=step.name,
        returncode=completed.returncode,
        output=combined_output or "no output",
    )


def summarize(results: list[GateResult]) -> list[str]:
    lines: list[str] = []
    for result in results:
        status = "PASS" if result.returncode == 0 else "FAIL"
        first_line = result.output.splitlines()[0]
        lines.append(f"{status}: {result.name}: {first_line}")
    return lines


def main() -> None:
    with TemporaryDirectory() as temp_dir:
        project = Path(temp_dir)
        (project / "support_tool.py").write_text(
            "def normalize(value):\n    return value.strip().lower()\n",
            encoding="utf-8",
        )
        steps = [
            GateStep(
                name="compile",
                command=[sys.executable, "-m", "py_compile", "support_tool.py"],
            )
        ]
        results = [run_gate_step(step, project) for step in steps]

    for line in summarize(results):
        print(line)


if __name__ == "__main__":
    main()
