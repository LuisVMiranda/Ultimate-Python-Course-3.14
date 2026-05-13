from dataclasses import dataclass


@dataclass(frozen=True)
class FrameBudgetReport:
    target_fps: int
    budget_ms: float
    average_ms: float
    worst_ms: float
    missed_frames: int

    @property
    def stable(self) -> bool:
        return self.missed_frames == 0


def frame_budget_ms(target_fps: int) -> float:
    if target_fps <= 0:
        raise ValueError("target_fps must be positive")
    return 1000.0 / target_fps


def summarize_frame_times(samples_ms: list[float], target_fps: int = 60) -> FrameBudgetReport:
    if not samples_ms:
        raise ValueError("at least one frame sample is required")
    if any(sample < 0 for sample in samples_ms):
        raise ValueError("frame samples cannot be negative")

    budget = frame_budget_ms(target_fps)
    missed = sum(1 for sample in samples_ms if sample > budget)
    return FrameBudgetReport(
        target_fps=target_fps,
        budget_ms=round(budget, 2),
        average_ms=round(sum(samples_ms) / len(samples_ms), 2),
        worst_ms=round(max(samples_ms), 2),
        missed_frames=missed,
    )


def explain_report(report: FrameBudgetReport) -> str:
    status = "stable" if report.stable else "needs attention"
    return (
        f"{report.target_fps} FPS budget: {report.budget_ms} ms | "
        f"average: {report.average_ms} ms | worst: {report.worst_ms} ms | "
        f"missed: {report.missed_frames} | {status}"
    )


if __name__ == "__main__":
    samples = [12.0, 13.5, 15.8, 21.0, 12.7]
    print(explain_report(summarize_frame_times(samples, target_fps=60)))
