from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkloadSignal:
    name: str
    waits_on_io: bool
    uses_shared_state: bool
    cpu_heavy: bool
    repeats_same_inputs: bool


def recommend_model(signal: WorkloadSignal) -> str:
    if signal.cpu_heavy and not signal.uses_shared_state:
        return "consider process or interpreter workers after measuring serialization cost"
    if signal.waits_on_io and not signal.uses_shared_state:
        return "consider asyncio with timeouts and structured cancellation"
    if signal.waits_on_io and signal.uses_shared_state:
        return "consider bounded thread workers with locks or queues"
    if signal.repeats_same_inputs:
        return "consider a small cache with explicit invalidation"
    return "start sequential and measure before changing"


def demo() -> None:
    signals = (
        WorkloadSignal("fixture validation", False, False, False, False),
        WorkloadSignal("fake status enrichment", True, False, False, False),
        WorkloadSignal("summary by team", False, False, False, True),
    )
    for signal in signals:
        print(f"{signal.name}: {recommend_model(signal)}")


if __name__ == "__main__":
    demo()