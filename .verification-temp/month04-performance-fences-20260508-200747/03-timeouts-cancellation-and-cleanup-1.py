from __future__ import annotations

import asyncio
from dataclasses import dataclass


@dataclass(frozen=True)
class ProbeResult:
    name: str
    status: str
    cleanup_recorded: bool


class ProbeRecorder:
    def __init__(self) -> None:
        self.cleaned_names: list[str] = []

    def mark_cleaned(self, name: str) -> None:
        self.cleaned_names.append(name)


async def slow_probe(name: str, delay_seconds: float, recorder: ProbeRecorder) -> str:
    try:
        await asyncio.sleep(delay_seconds)
        return "ok"
    finally:
        recorder.mark_cleaned(name)


async def probe_with_timeout(name: str, delay_seconds: float, timeout_seconds: float) -> ProbeResult:
    recorder = ProbeRecorder()
    try:
        async with asyncio.timeout(timeout_seconds):
            status = await slow_probe(name, delay_seconds, recorder)
    except TimeoutError:
        status = "timeout"
    return ProbeResult(
        name=name,
        status=status,
        cleanup_recorded=name in recorder.cleaned_names,
    )


async def main() -> None:
    fast = await probe_with_timeout("billing", delay_seconds=0.05, timeout_seconds=0.2)
    slow = await probe_with_timeout("search", delay_seconds=0.3, timeout_seconds=0.1)

    for result in [fast, slow]:
        print(f"{result.name}: {result.status}, cleanup={result.cleanup_recorded}")


if __name__ == "__main__":
    asyncio.run(main())
