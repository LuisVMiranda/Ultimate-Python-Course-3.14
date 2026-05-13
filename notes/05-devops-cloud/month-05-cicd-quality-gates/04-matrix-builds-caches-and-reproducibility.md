# Matrix Builds, Caches And Reproducibility

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a matrix build does.
- Decide when cache use helps or hurts a pipeline.
- Describe reproducibility in beginner-friendly terms.
- Review pipeline settings for speed, determinism, and cost.

## 🧠 Layman Explanation

A matrix build is like checking the same recipe in several kitchens. You might test a package on different Python versions or operating systems. If it works everywhere you support, the team has better evidence.

> Key mental model: matrix builds broaden evidence, while caches trade storage complexity for faster repeat work.

Reproducibility means the same inputs should produce the same result. In CI, that means the runner should install known dependencies, run known commands, and avoid hidden machine assumptions.

## 🌍 Why This Matters

DevOps and platform teams balance speed, coverage, and cost. A matrix with too many combinations wastes time. A cache with weak keys can reuse the wrong files. A non-reproducible pipeline creates failures that only happen on the CI runner.

| Tool | Benefit | Risk | Professional Rule |
|---|---|---|---|
| Matrix | Tests supported environments | More runtime and cost | Test only supported targets |
| Cache | Speeds repeated installs | Stale or poisoned state | Key by lock files and platform |
| Pinning | Reduces drift | Needs maintenance | Review upgrades intentionally |
| Lock files | Capture dependencies | Can be ignored | Use one install path everywhere |

## 📚 Concept Walkthrough

Use a matrix when the project promises support for multiple versions or operating systems. A course project targeting Python 3.14 may only need one version at first. A library might test Python 3.12, 3.13, and 3.14.

Use caches for expensive, repeatable downloads. Do not cache secrets, generated private reports, or unreviewed build outputs. Cache keys should include the operating system and dependency lock file hash when a lock file exists.

## 💻 Code Example

This example builds a small matrix plan and estimates whether the plan is too broad for a beginner project.

```python
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class MatrixJob:
    os_name: str
    python_version: str
    command: str


def build_matrix(os_names: list[str], python_versions: list[str]) -> list[MatrixJob]:
    return [
        MatrixJob(os_name, python_version, "python -m unittest discover")
        for os_name, python_version in product(os_names, python_versions)
    ]


def review_matrix(jobs: list[MatrixJob], max_jobs: int = 4) -> list[str]:
    findings: list[str] = []
    if len(jobs) > max_jobs:
        findings.append(f"REVIEW: matrix has {len(jobs)} jobs; start smaller")
    if not any(job.python_version == "3.14" for job in jobs):
        findings.append("BLOCKER: Python 3.14 baseline is missing")
    if len({job.command for job in jobs}) != 1:
        findings.append("REVIEW: matrix jobs should share the same test command")
    return findings or ["OK: matrix is focused"]


if __name__ == "__main__":
    jobs = build_matrix(["ubuntu-latest", "windows-latest"], ["3.14"])
    for job in jobs:
        print(f"{job.os_name} / Python {job.python_version}: {job.command}")
    for finding in review_matrix(jobs):
        print(finding)
```

## ⚠️ Common Mistakes

- Testing unsupported versions because a copied workflow included them.
- Treating cache hits as proof that dependencies are correct.
- Letting CI install dependencies differently than local development.
- Running an oversized matrix on every tiny documentation change.

## 💡 Reminder

Use matrices and caches because the project needs them, not because the workflow looks more advanced.

## 🧼 Clean-Code Lens

- Write down which environments the project supports.
- Keep one test command across matrix jobs when possible.
- Cache only dependency data that can be regenerated.
- Prefer locked or documented dependency inputs.

## 🧪 Practice Tasks

1. Create a matrix for Linux only and Python 3.14 only.
2. Add Windows to the matrix and explain the tradeoff.
3. Write a cache key that includes operating system and dependency file.
4. Identify one file or folder that should never be cached.

## ✅ Knowledge Check

1. What does a matrix build test?
2. Why can too many matrix combinations be wasteful?
3. What is a cache key?
4. Why should secrets never be cached?
5. What does reproducibility mean in CI?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: environment combinations, support promise
  CONSIDER: cache key, dependency inputs, operating system
  WATCH: secrets and private artifacts are not cache data
  WATCH: reproducible means same inputs, same expected result
END
```

## 🔗 Resources

- [Official Python 3.14 `itertools` documentation](https://docs.python.org/3.14/library/itertools.html)
- [GitHub Actions: Using a matrix](https://docs.github.com/en/actions/using-jobs/using-a-matrix-for-your-jobs)
- [GitHub Actions: Dependency caching](https://docs.github.com/en/actions/using-workflows/caching-dependencies-to-speed-up-workflows)

## 🧭 Takeaways

- Matrix builds increase evidence when they match real support targets.
- Caches are performance tools, not correctness tools.
- Reproducible pipelines make failures easier to trust and fix.
