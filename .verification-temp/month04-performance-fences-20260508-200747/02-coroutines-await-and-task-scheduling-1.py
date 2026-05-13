from __future__ import annotations

import asyncio
from dataclasses import dataclass


@dataclass(frozen=True)
class ServiceCheck:
    name: str
    delay_seconds: float
    expected_status: str


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: str
    healthy: bool


async def fetch_status(check: ServiceCheck) -> CheckResult:
    await asyncio.sleep(check.delay_seconds)
    status = check.expected_status.strip().lower()
    return CheckResult(name=check.name, status=status, healthy=status == "ok")


async def run_checks(checks: list[ServiceCheck]) -> list[CheckResult]:
    tasks: list[asyncio.Task[CheckResult]] = []
    for check in checks:
        task = asyncio.create_task(fetch_status(check), name=f"check:{check.name}")
        tasks.append(task)

    results: list[CheckResult] = []
    for task in tasks:
        result = await task
        results.append(result)
    return results


def format_summary(results: list[CheckResult]) -> str:
    lines = ["Async service summary"]
    for result in sorted(results, key=lambda item: item.name):
        marker = "PASS" if result.healthy else "REVIEW"
        lines.append(f"- {result.name}: {marker} ({result.status})")
    return "\n".join(lines)


async def main() -> None:
    checks = [
        ServiceCheck("billing", 0.1, "ok"),
        ServiceCheck("search", 0.2, "slow"),
        ServiceCheck("support", 0.1, "ok"),
    ]
    results = await run_checks(checks)
    print(format_summary(results))


if __name__ == "__main__":
    asyncio.run(main())
