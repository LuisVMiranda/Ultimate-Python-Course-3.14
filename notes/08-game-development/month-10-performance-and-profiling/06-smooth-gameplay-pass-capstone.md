# Smooth Gameplay Pass Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine timing, profiling, caching, and spatial indexing in one workflow.
- Compare baseline and optimized gameplay costs.
- Write a local performance report without leaking private paths.
- Add regression tests that protect gameplay behavior and budget expectations.

## 🧠 Layman Explanation

A smooth gameplay pass is a tune-up. You do not replace the whole game. You measure what feels rough, fix the worst waste, and prove the game still behaves the same.

> Key mental model: a performance pass is a measured maintenance task, not a rewrite.

## 🌍 Why This Matters

Real projects rarely become smooth from one magic trick. They become smoother through repeated small passes: measure frame cost, find hotspots, reduce repeated work, test correctness, and record the result. This capstone keeps the workload local and deterministic so learners can rerun it safely.

## 📚 Concept Walkthrough

| Capstone Part | Responsibility | Professional Habit |
|---|---|---|
| Baseline loop | Simulates a costly update | Measure before changing |
| Asset cache | Avoids repeated preparation | Cache stable work |
| Spatial grid | Narrows collision checks | Reduce comparisons |
| JSON report | Records summary only | Avoid private path leakage |
| Tests | Protect behavior | Keep optimization honest |

## 💻 Code Example

```python
import json
import time
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.left + self.width

    @property
    def bottom(self) -> int:
        return self.top + self.height


@dataclass(frozen=True)
class RunSummary:
    label: str
    collisions: int
    asset_loads: int
    elapsed_ms: float


def overlaps(left: Box, right: Box) -> bool:
    return (
        left.left < right.right
        and left.right > right.left
        and left.top < right.bottom
        and left.bottom > right.top
    )


def make_level() -> tuple[list[Box], list[Box]]:
    actors = [Box((index * 7) % 240, (index * 11) % 160, 10, 10) for index in range(80)]
    walls = [Box((index * 13) % 240, (index * 17) % 160, 12, 12) for index in range(140)]
    return actors, walls


def load_asset(name: str, load_counter: dict[str, int]) -> str:
    load_counter[name] = load_counter.get(name, 0) + 1
    return f"prepared:{name}"


def baseline_pass(actors: list[Box], walls: list[Box]) -> RunSummary:
    loads: dict[str, int] = {}
    start = time.perf_counter()
    collisions = 0
    for actor in actors:
        load_asset("player", loads)
        for wall in walls:
            if overlaps(actor, wall):
                collisions += 1
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return RunSummary("baseline", collisions, sum(loads.values()), round(elapsed_ms, 3))


def cell_for(box: Box, cell_size: int) -> tuple[int, int]:
    return (box.left // cell_size, box.top // cell_size)


def build_grid(walls: list[Box], cell_size: int) -> dict[tuple[int, int], list[Box]]:
    grid: dict[tuple[int, int], list[Box]] = {}
    for wall in walls:
        grid.setdefault(cell_for(wall, cell_size), []).append(wall)
    return grid


def nearby_cells(box: Box, cell_size: int) -> list[tuple[int, int]]:
    base_x, base_y = cell_for(box, cell_size)
    return [(base_x + dx, base_y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]


def optimized_pass(actors: list[Box], walls: list[Box]) -> RunSummary:
    loads: dict[str, int] = {}
    asset_cache = {"player": load_asset("player", loads)}
    grid = build_grid(walls, cell_size=32)

    start = time.perf_counter()
    collisions = 0
    for actor in actors:
        _prepared_player = asset_cache["player"]
        for cell in nearby_cells(actor, cell_size=32):
            for wall in grid.get(cell, []):
                if overlaps(actor, wall):
                    collisions += 1
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return RunSummary("optimized", collisions, sum(loads.values()), round(elapsed_ms, 3))


def write_report(path: Path, summaries: list[RunSummary]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": 1,
        "note": "local summary only; no absolute source paths stored",
        "runs": [summary.__dict__ for summary in summaries],
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def run_capstone(report_path: Path) -> list[RunSummary]:
    actors, walls = make_level()
    summaries = [baseline_pass(actors, walls), optimized_pass(actors, walls)]
    write_report(report_path, summaries)
    return summaries


class SmoothGameplayTests(unittest.TestCase):
    def test_optimized_keeps_collision_result(self) -> None:
        actors, walls = make_level()
        self.assertEqual(baseline_pass(actors, walls).collisions, optimized_pass(actors, walls).collisions)

    def test_optimized_loads_asset_once(self) -> None:
        actors, walls = make_level()
        self.assertEqual(optimized_pass(actors, walls).asset_loads, 1)

    def test_report_omits_absolute_paths(self) -> None:
        report_path = Path(".verification-temp") / "month10-capstone-report" / "report.json"
        run_capstone(report_path)
        text = report_path.read_text(encoding="utf-8")
        self.assertNotIn(str(Path.cwd()), text)
        self.assertIn('"schema_version": 1', text)


if __name__ == "__main__":
    summaries = run_capstone(Path(".verification-temp") / "month10-capstone-report" / "report.json")
    for summary in summaries:
        print(summary)
    unittest.main(argv=["smooth-gameplay-tests"], exit=False)
```

This capstone measures a small deterministic workload. On some machines the timing difference may be small, but the structural wins are stable: fewer asset loads and fewer collision candidates while preserving the collision result.

## ⚠️ Common Mistakes

- Treating a performance pass as permission to rewrite unrelated systems.
- Keeping only the optimized version without a correctness comparison.
- Writing reports with absolute source paths or usernames.
- Assuming one local timing run proves performance everywhere.
- Optimizing so aggressively that beginner learners can no longer explain the code.

## 💡 Reminder

A smooth gameplay pass should leave the game easier to trust, not harder to maintain.

## 🧼 Clean-Code Lens

- Keep baseline and optimized paths comparable during the learning phase.
- Use local reports with schema versions.
- Preserve collision behavior before celebrating speed.
- Cache stable work and rebuild indexes only when source data changes.
- Keep performance tests tolerant of machine variability.

## 🧪 Practice Tasks

1. Add a `candidate_checks` count to both passes.
2. Add a budget assertion that checks asset loads instead of raw milliseconds.
3. Write a short changelog entry explaining the performance pass.
4. Add a `profile_capstone()` helper using `cProfile`.
5. Explain when the baseline path should be removed from production code.

## ✅ Knowledge Check

1. Why does the capstone keep baseline and optimized passes together?
2. What does the asset-load count prove?
3. Why should the JSON report include a schema version?
4. Why does the test avoid strict millisecond assertions?
5. What should be profiled next if collisions are no longer the hotspot?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  COMPARE: correctness, before, after
END

CHECK 2
BEGIN
  LOOK AT: cache, one stable load
END

CHECK 3
BEGIN
  CONSIDER: future report format, compatibility
END

CHECK 4
BEGIN
  WATCH: machine variability, background load
END

CHECK 5
BEGIN
  MEASURE: profile again, next cumulative hotspot
END
```

## 🔗 Resources

- [Official Python documentation: cProfile and profile](https://docs.python.org/3.14/library/profile.html)
- [Official Python documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [pygame-ce documentation: Clock](https://pyga.me/docs/ref/time.html#pygame.time.Clock)

## 🧭 Takeaways

- A performance pass should be measured, narrow, and behavior-preserving.
- Caching and spatial indexing can improve smoothness without changing player rules.
- Local performance reports should record useful summaries without private path leakage.
