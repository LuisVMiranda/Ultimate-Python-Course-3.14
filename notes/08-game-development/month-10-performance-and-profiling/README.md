# Month 10: Performance And Profiling

## 🎯 Month Goal

This month teaches learners to make games smoother by measuring first, profiling real bottlenecks, and applying small optimizations that preserve clarity. By the end, learners can read frame-time data, use `cProfile`, cache repeated work, reduce collision/render cost, and build a smooth gameplay pass without guessing.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Performance mental models | Explain frame budgets, spikes, averages, and player-facing smoothness. |
| 2 | Measurement tools | Collect frame samples and profile slow functions with standard-library tools. |
| 3 | Targeted improvements | Cache assets, reduce repeated work, and narrow collision/render loops. |
| 4 | Regression checks and capstone | Build a measured smooth gameplay pass with local reports. |

## Lessons

1. `01-performance-mental-models-and-frame-budgets.md`
2. `02-measuring-frame-time-and-fps.md`
3. `03-profiling-hotspots-with-cprofile.md`
4. `04-caching-assets-and-avoiding-per-frame-work.md`
5. `05-optimizing-collision-and-render-work.md`
6. `06-smooth-gameplay-pass-capstone.md`

## Capstone

Learners build a standard-library smooth gameplay pass. The capstone simulates a small arcade level, measures baseline frame costs, applies caching and spatial indexing, compares before/after summaries, writes a local JSON performance report, and includes regression tests for frame budgets and gameplay correctness.

## Quality Gates

- Learner can explain why frame-time spikes matter more than a single average FPS number.
- Learner can measure with `time.perf_counter()` and profile with `cProfile` before optimizing.
- Learner can keep cached data bounded and clear.
- Learner can reduce collision/render work without changing game rules.
- Learner can write local, privacy-aware performance reports that avoid leaking absolute machine paths.
