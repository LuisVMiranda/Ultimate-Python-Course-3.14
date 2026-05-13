from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkloadProfile:
    mostly_waiting: bool
    cpu_heavy: bool
    needs_strong_process_isolation: bool
    simple_copyable_messages: bool
    task_count: int


def recommend_tool(profile: WorkloadProfile) -> str:
    if profile.task_count <= 1:
        return "sequential: one task is usually not worth worker overhead"
    if profile.needs_strong_process_isolation:
        return "processes: use OS-level isolation and mature process tooling"
    if profile.mostly_waiting and not profile.cpu_heavy:
        return "async or threads: overlap waiting work before adding CPU workers"
    if profile.cpu_heavy and profile.simple_copyable_messages:
        return "subinterpreters or processes: measure both with realistic batches"
    if profile.cpu_heavy:
        return "redesign messages first: large shared state will hide parallel benefits"
    return "sequential first: measure before adding concurrency"


def main() -> None:
    profile = WorkloadProfile(
        mostly_waiting=False,
        cpu_heavy=True,
        needs_strong_process_isolation=False,
        simple_copyable_messages=True,
        task_count=100,
    )
    print(recommend_tool(profile))


if __name__ == "__main__":
    main()