# Performance Mental Models And Frame Budgets

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain performance in terms of player experience, not bragging numbers.
- Convert a target frame rate into a frame-time budget.
- Detect frame spikes from measured samples.
- Keep optimization work focused on the slowest proven problem.

## 🧠 Layman Explanation

A game is like a flipbook. Each page must be prepared quickly enough that the motion looks smooth. If one page takes too long, the player feels a hitch even if most other pages are fine.

> Key mental model: smoothness is about consistent frame time, not just a big average FPS number.

## 🌍 Why This Matters

Professional game teams often work with budgets. A 60 FPS target means each frame has about 16.67 milliseconds for input, updates, collisions, drawing, audio work, and operating-system overhead. Python games can feel good when the code measures honestly and avoids repeated waste.

| Target | Approximate Frame Budget | What It Means |
|---:|---:|---|
| 30 FPS | 33.33 ms | Good for slower prototypes and simple visuals. |
| 60 FPS | 16.67 ms | Common smooth target for arcade-style movement. |
| 120 FPS | 8.33 ms | Harder target; small waste becomes visible quickly. |

## 📚 Concept Walkthrough

Performance work starts with three questions:

1. What does the player feel?
2. What did we measure?
3. Which change fixes the measured problem with the least complexity?

Frame spikes are especially important. A game with most frames at 10 ms but occasional frames at 80 ms can feel worse than a game that steadily uses 20 ms.

## 💻 Code Example

```python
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
```

This example does not optimize anything yet. It teaches the habit: collect samples, compare them to a target, and describe the result in plain language.

## ⚠️ Common Mistakes

- Saying "it feels slow" without collecting any frame-time samples.
- Optimizing code that does not run often.
- Chasing 120 FPS before the game is stable at 60 FPS.
- Looking only at average time and ignoring worst-frame spikes.
- Making code harder to read for a tiny improvement the player cannot feel.

## 💡 Reminder

Performance work should start with evidence and end with a simpler player experience.

## 🧼 Clean-Code Lens

- Store the target frame rate in one named setting.
- Keep measurement code separate from gameplay rules.
- Report averages and worst frames together.
- Prefer small changes that reduce repeated work.
- Delete temporary instrumentation when it no longer helps.

## 🧪 Practice Tasks

1. Change the sample list so the report becomes stable at 60 FPS.
2. Add a `spike_count()` helper for frames above twice the budget.
3. Explain why `target_fps=0` should raise an error.
4. Add a report field for `sample_count`.
5. Write a one-paragraph performance note for a teammate.

## ✅ Knowledge Check

1. What is a frame-time budget?
2. Why can a game with a good average FPS still feel bad?
3. Why should optimization start with measurement?
4. What does `missed_frames` mean in the example?
5. Why should measurement code stay separate from game rules?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: milliseconds allowed per frame
END

CHECK 2
BEGIN
  WATCH: worst frame, spike, hitch
END

CHECK 3
BEGIN
  CONSIDER: evidence, bottleneck, avoid guessing
END

CHECK 4
BEGIN
  COMPARE: sample time, budget_ms
END

CHECK 5
BEGIN
  PREFER: reusable rules, temporary instrumentation, low coupling
END
```

## 🔗 Resources

- [Official Python documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce documentation: time and Clock](https://pyga.me/docs/ref/time.html)

## 🧭 Takeaways

- Frame-time budgets turn "smooth" into something measurable.
- Spikes matter because players feel interruptions.
- Good performance work improves the slowest real problem without damaging clarity.
