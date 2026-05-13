# Matrix Builds And Cross-Platform Feedback

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain matrix builds in plain language.
- Decide when multiple Python versions or operating systems are useful.
- Recognize the cost of noisy matrices.
- Generate and filter a simple matrix with Python.

## 🧠 Layman Explanation

A matrix build is a checklist that repeats the same job under different conditions. Instead of testing only one runner, CI can test Python 3.14 on Linux, Windows, and macOS, or compare several Python versions.

It is like trying the same recipe in different kitchens. If the recipe fails only in one kitchen, you learn something important about portability.

> Key mental model: a matrix multiplies confidence and cost at the same time.

## 🌍 Why This Matters

Python projects often behave differently across operating systems. File paths, line endings, executable names, shell behavior, and case sensitivity can all surprise a team. Matrix builds help catch those differences before users do.

But a matrix is not free. More jobs mean more logs, more waiting, more cache complexity, and more failure combinations. Professional teams choose matrices based on real support targets.

## 📚 Concept Walkthrough

| Matrix Choice | Useful When | Possible Cost |
|---|---|---|
| One OS, one Python | Beginner project or early pipeline | Misses platform-specific bugs |
| One OS, many Python versions | Library supports multiple Python versions | More dependency combinations |
| Many OSes, one Python | App targets Windows, macOS, and Linux | More runner time |
| Many OSes, many Python versions | Published package with broad support | Many failures to interpret |

Example workflow fragment:

```yaml
strategy:
  fail-fast: false
  matrix:
    os: [ubuntu-latest, windows-latest]
    python-version: ["3.14"]

runs-on: ${{ matrix.os }}
```

`fail-fast: false` can be useful while learning because it lets every matrix entry report its result instead of cancelling the rest after the first failure.

## 💻 Code Example

This local example creates a matrix plan and filters unsupported combinations.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MatrixEntry:
    os_name: str
    python_version: str


def build_matrix(os_names: list[str], python_versions: list[str]) -> list[MatrixEntry]:
    entries: list[MatrixEntry] = []
    for os_name in os_names:
        for version in python_versions:
            entries.append(MatrixEntry(os_name, version))
    return entries


def filter_supported(entries: list[MatrixEntry]) -> list[MatrixEntry]:
    supported: list[MatrixEntry] = []
    for entry in entries:
        if entry.os_name == "windows-latest" and entry.python_version.startswith("pypy"):
            continue
        supported.append(entry)
    return supported


matrix = build_matrix(["ubuntu-latest", "windows-latest"], ["3.14", "pypy3.10"])
for entry in filter_supported(matrix):
    print(f"{entry.os_name} with Python {entry.python_version}")
```

The example keeps the decision visible. Real workflow files can use `include` and `exclude`, but the same design question remains: which environments are worth testing?

## ⚠️ Common Mistakes

- Adding every possible version before the project has stable basic checks.
- Treating a platform-specific failure as random noise.
- Cancelling all matrix jobs too early while diagnosing portability.
- Forgetting that Windows shell behavior can differ from Linux shell behavior.
- Testing versions the project does not actually support.

## 💡 Reminder

Use a matrix to match support promises, not to look impressive.

## 🧼 Clean-Code Lens

- Keep matrix entries meaningful.
- Name jobs so reviewers can see the failing environment.
- Start with one Python baseline before expanding.
- Prefer cross-platform Python commands over shell-specific commands.
- Document why each environment is included.

## 🧪 Practice Tasks

1. Add `macos-latest` to the local matrix.
2. Add Python `3.13` and decide whether the project claims to support it.
3. Add a filter that excludes one specific OS and version pair.
4. Write a short reason for testing on Windows.
5. Explain when `fail-fast: false` helps debugging.

## ✅ Knowledge Check

1. What does a matrix build repeat?
2. Why can more matrix entries make CI harder to use?
3. What is one real Python behavior that can differ by operating system?
4. Why should matrix choices match support promises?
5. Why might a beginner project start with only one matrix entry?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: same job, different OS, different Python version
END

CHECK 2
BEGIN
  KEYWORDS: runtime, logs, noise, failure combinations
END

CHECK 3
BEGIN
  KEYWORDS: paths, line endings, shell, case sensitivity
END

CHECK 4
BEGIN
  KEYWORDS: honest support, user expectations, maintenance cost
END

CHECK 5
BEGIN
  KEYWORDS: simplicity, trust first, easier debugging
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Actions documentation: running variations of jobs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)
- [GitHub Actions documentation: building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- [actions/setup-python official README](https://github.com/actions/setup-python)

## 🧭 Takeaways

- Matrix builds repeat the same job across chosen environments.
- More coverage creates more cost and more output to interpret.
- Cross-platform CI is most valuable when the project truly supports multiple platforms.
- Start small, then expand based on real risk.
