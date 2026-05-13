from dataclasses import dataclass
import time


@dataclass(frozen=True)
class SamplingPlan:
    interval_seconds: float
    work_window_seconds: float
    last_sample_at: float


def validate_plan(plan: SamplingPlan) -> None:
    if plan.interval_seconds <= 0:
        raise ValueError("interval_seconds must be positive")
    if plan.work_window_seconds <= 0:
        raise ValueError("work_window_seconds must be positive")
    if plan.work_window_seconds >= plan.interval_seconds:
        raise ValueError("work window should be shorter than the sampling interval")
    if plan.last_sample_at < 0:
        raise ValueError("last_sample_at cannot be negative")


def should_sample(now: float, plan: SamplingPlan) -> bool:
    validate_plan(plan)
    if now < plan.last_sample_at:
        raise ValueError("monotonic time moved backward in the simulation")
    return now - plan.last_sample_at >= plan.interval_seconds


def next_sleep_seconds(now: float, plan: SamplingPlan) -> float:
    validate_plan(plan)
    elapsed = now - plan.last_sample_at
    if elapsed >= plan.interval_seconds:
        return 0.0
    return plan.interval_seconds - elapsed


plan = SamplingPlan(interval_seconds=30.0, work_window_seconds=2.0, last_sample_at=100.0)
for now in [110.0, 129.5, 130.0]:
    print(f"now={now}: sample={should_sample(now, plan)}, sleep={next_sleep_seconds(now, plan):.1f}s")

real_now = time.monotonic()
print(f"Real monotonic clock is available for production adapters: {real_now:.2f}")
