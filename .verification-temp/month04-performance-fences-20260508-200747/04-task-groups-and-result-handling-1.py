from __future__ import annotations

import asyncio
from dataclasses import dataclass


@dataclass(frozen=True)
class CheckRequest:
    name: str
    delay_seconds: float
    expected_status: str


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: str
    detail: str


async def read_status(request: CheckRequest) -> str:
    await asyncio.sleep(request.delay_seconds)
    if request.expected_status == "error":
        raise ValueError("simulated probe failure")
    return request.expected_status


async def check_one(request: CheckRequest, timeout_seconds: float) -> CheckResult:
    try:
        async with asyncio.timeout(timeout_seconds):
            status = await read_status(request)
    except TimeoutError:
        return CheckResult(request.name, "timeout", "probe exceeded timeout")
    except ValueError as exc:
        return CheckResult(request.name, "error", str(exc))

    if status == "ok":
        return CheckResult(request.name, "ok", "service is healthy")
    return CheckResult(request.name, "review", f"reported {status}")


async def run_grouped_checks(requests: list[CheckRequest], timeout_seconds: float) -> list[CheckResult]:
    tasks: list[asyncio.Task[CheckResult]] = []
    async with asyncio.TaskGroup() as group:
        for request in requests:
            task = group.create_task(check_one(request, timeout_seconds), name=f"check:{request.name}")
            tasks.append(task)
    return [task.result() for task in tasks]


def summarize(results: list[CheckResult]) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.status] = counts.get(result.status, 0) + 1
    lines = ["Grouped async check summary"]
    for status, count in sorted(counts.items()):
        lines.append(f"- {status}: {count}")
    for result in sorted(results, key=lambda item: item.name):
        lines.append(f"{result.name}: {result.status} ({result.detail})")
    return "\n".join(lines)


async def main() -> None:
    requests = [
        CheckRequest("billing", 0.05, "ok"),
        CheckRequest("search", 0.20, "slow"),
        CheckRequest("support", 0.30, "ok"),
        CheckRequest("reports", 0.05, "error"),
    ]
    results = await run_grouped_checks(requests, timeout_seconds=0.15)
    print(summarize(results))


if __name__ == "__main__":
    asyncio.run(main())
