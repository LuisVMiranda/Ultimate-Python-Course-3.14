# Profiling Hotspots With cProfile

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a profiler shows.
- Use `cProfile` and `pstats` to inspect a slow function.
- Sort profile output by cumulative time.
- Choose an optimization target based on measured evidence.

## 🧠 Layman Explanation

If a kitchen is slow, a manager should not guess which cook is the problem. They watch the workflow: chopping, cooking, plating, cleaning. A profiler does the same for code. It shows which functions ran often and where time was spent.

> Key mental model: a profiler turns "something is slow" into "this function costs the most."

## 🌍 Why This Matters

Games call update code many times. A small inefficient function can become expensive when it runs every frame for every enemy, tile, or projectile. Python's standard library includes `cProfile`, which is recommended for most profiling work, and `pstats`, which formats the results.

| Profile Term | Meaning | Game Example |
|---|---|---|
| Calls | How often a function ran | Collision check per enemy |
| Internal time | Time in the function itself | Looping through all walls |
| Cumulative time | Time in the function and helpers | Update system plus collision helpers |
| Sort key | How results are ordered | Show biggest cumulative cost first |

## 📚 Concept Walkthrough

Profiling is not the same as benchmarking. A profiler adds overhead, but it is excellent for finding where a program spends time. For tiny timing comparisons, use careful benchmarks. For "which part of the game is slow?", profile a realistic workload.

## 💻 Code Example

```python
import cProfile
import io
import pstats
from dataclasses import dataclass
from pstats import SortKey


@dataclass(frozen=True)
class Actor:
    x: int
    y: int
    team: str


def distance_squared(left: Actor, right: Actor) -> int:
    return (left.x - right.x) ** 2 + (left.y - right.y) ** 2


def count_nearby_enemies(actors: list[Actor], radius: int) -> int:
    radius_squared = radius * radius
    total = 0
    for actor in actors:
        if actor.team != "enemy":
            continue
        for other in actors:
            if other.team == "player" and distance_squared(actor, other) <= radius_squared:
                total += 1
    return total


def build_scene(enemy_count: int = 200) -> list[Actor]:
    actors = [Actor(10, 10, "player")]
    for index in range(enemy_count):
        actors.append(Actor(index % 40, index // 40, "enemy"))
    return actors


def profile_workload() -> str:
    actors = build_scene()
    profiler = cProfile.Profile()
    profiler.enable()
    result = count_nearby_enemies(actors, radius=8)
    profiler.disable()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.strip_dirs().sort_stats(SortKey.CUMULATIVE).print_stats(6)
    return f"nearby enemies: {result}\n{stream.getvalue()}"


if __name__ == "__main__":
    print(profile_workload())
```

The nested loop is intentionally simple so the profile has something to reveal. The next lesson focuses on improving repeated work without turning beginner code into a maze.

## ⚠️ Common Mistakes

- Profiling a tiny fake workload that does not match the real game.
- Sorting only by function name and missing the expensive call path.
- Sharing profile dumps that include private local paths.
- Optimizing before confirming the result is a real hotspot.
- Replacing readable code with complex code after a tiny profile difference.

## 💡 Reminder

Use the profiler to choose where to look; use tests to prove the optimized code still behaves the same.

## 🧼 Clean-Code Lens

- Put the workload in a named function so it is easy to profile.
- Use `strip_dirs()` before sharing text output.
- Prefer `SortKey.CUMULATIVE` when helpers matter.
- Keep the original behavior covered by tests before changing algorithms.
- Profile again after the change.

## 🧪 Practice Tasks

1. Increase `enemy_count` and observe which function dominates.
2. Sort by `SortKey.TIME` and compare the report.
3. Add a second player and explain how the nested loop changes.
4. Write a note describing the suspected bottleneck.
5. Add tests for `distance_squared()` before optimizing collision checks.

## ✅ Knowledge Check

1. What does `cProfile` collect?
2. Why is cumulative time useful?
3. Why does `strip_dirs()` help when sharing reports?
4. Why should profiling use a realistic workload?
5. Why are tests important before performance edits?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: calls, time, function execution
END

CHECK 2
BEGIN
  INCLUDE: helper calls, total path cost
END

CHECK 3
BEGIN
  WATCH: shorter output, fewer local paths
END

CHECK 4
BEGIN
  COMPARE: real enemies, real loops, real update pattern
END

CHECK 5
BEGIN
  PROTECT: behavior before algorithm change
END
```

## 🔗 Resources

- [Official Python documentation: cProfile and profile](https://docs.python.org/3.14/library/profile.html)
- [Official Python documentation: pstats](https://docs.python.org/3.14/library/profile.html#the-stats-class)
- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Profiling identifies hotspots more honestly than guessing.
- `cProfile` plus `pstats` is enough for many beginner and intermediate projects.
- Treat profile output as evidence, then preserve behavior with tests.
