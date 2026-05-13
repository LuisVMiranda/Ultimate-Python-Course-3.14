from dataclasses import dataclass, asdict
import json
import subprocess
import time


@dataclass(frozen=True)
class TestSummary:
    command: list[str]
    exit_code: int
    duration_seconds: float
    status: str


def run_test_gate(command: list[str], timeout_seconds: int = 20) -> TestSummary:
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            command,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
        exit_code = completed.returncode
    except subprocess.TimeoutExpired:
        exit_code = 124

    duration = round(time.perf_counter() - started, 3)
    status = "passed" if exit_code == 0 else "failed"
    return TestSummary(command, exit_code, duration, status)


def to_json(summary: TestSummary) -> str:
    return json.dumps(asdict(summary), indent=2, sort_keys=True)


if __name__ == "__main__":
    summary = run_test_gate(["python", "-c", "print('tests passed')"])
    print(to_json(summary))
    raise SystemExit(summary.exit_code)