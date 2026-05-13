# 01 - Python 3.14 Feature Readiness and Compatibility

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why professional developers evaluate new language features before using them everywhere.
- Identify the Python 3.14 features this month will use.
- Write a small compatibility check for optional standard-library capabilities.
- Separate version requirements from feature enthusiasm.
- Document adoption decisions in a way teammates can review.

## 🧠 Layman Explanation

New Python features are like new tools in a workshop. A new tool may save time, make work safer, or make a job possible that was awkward before. But a professional does not replace every tool on the first day. They ask: What problem does this solve? Does our environment support it? Can the team maintain it? What happens if it is missing?

Python 3.14 adds useful features, including template string literals, deferred annotations, new annotation introspection tools, `pathlib` copy and move helpers, and Zstandard compression support. The goal is not to memorize release notes. The goal is to learn how these features change real code decisions.

> Mental model: adopt a new feature when it makes the code clearer, safer, or more maintainable for the environment you actually run.

## 🌍 Why This Matters

In real work, Python versions are not abstract. They affect:

- Which syntax your code can use.
- Which standard-library modules are available.
- Whether your package can run in company environments.
- Whether your examples work for teammates, CI, and production servers.
- How you write documentation and support notes.

This month uses Python 3.14 as the baseline, so it can teach current language behavior directly. A professional project should still make the requirement visible with `requires-python`, README notes, CI configuration, and helpful runtime errors.

## 📚 Python 3.14 Features in This Month

| Feature | Plain Meaning | Why It Matters |
|---|---|---|
| Template string literals | `t"..."` creates a template object instead of a final string | Lets your code inspect static and dynamic pieces before rendering |
| Deferred annotations | Type annotations are evaluated lazily by default | Reduces import-time work and improves forward references |
| `annotationlib` | Standard tools for reading annotations | Helps documentation and schema tools inspect annotations intentionally |
| `Path.copy()` and `Path.move()` | Object-oriented file copy and move helpers | Reduces direct dependence on `shutil` for common path workflows |
| `compression.zstd` | Standard Zstandard compression support | Adds fast report/archive compression without a third-party package |

These features are useful, but each has a boundary. T-strings are not a permission slip to render untrusted templates. Annotation introspection can execute code. File movement can overwrite data if you fail to set policy. Compression can hide large or sensitive content inside a smaller file.

## 💻 Compatibility Snapshot Example

Use a small diagnostic when a program depends on optional or version-specific capabilities:

```python
from dataclasses import dataclass
from importlib.util import find_spec
import sys


@dataclass(frozen=True, slots=True)
class RuntimeFeatureReport:
    python_version: str
    has_template_support: bool
    has_annotationlib: bool
    has_zstd: bool


def collect_runtime_features() -> RuntimeFeatureReport:
    return RuntimeFeatureReport(
        python_version=sys.version.split()[0],
        has_template_support=sys.version_info >= (3, 14),
        has_annotationlib=find_spec("annotationlib") is not None,
        has_zstd=find_spec("compression.zstd") is not None,
    )


def explain_missing_features(report: RuntimeFeatureReport) -> list[str]:
    messages: list[str] = []
    if not report.has_template_support:
        messages.append("Template string literals require Python 3.14 or newer.")
    if not report.has_annotationlib:
        messages.append("annotationlib is unavailable in this Python runtime.")
    if not report.has_zstd:
        messages.append("compression.zstd is unavailable in this Python build.")
    return messages
```

The example keeps the runtime check separate from program behavior. That makes it easy to test and easy to display in a CLI command such as `safereport doctor`.

## 🧭 Feature Adoption Checklist

| Question | Good Signal | Warning Signal |
|---|---|---|
| Does it solve a real problem? | It removes unsafe or confusing code | It is used only because it is new |
| Is the environment ready? | Python version and build are controlled | Users may run unknown Python versions |
| Is the feature documented? | README and errors explain requirements | Failures are cryptic syntax or import errors |
| Is the behavior testable? | Small functions expose decisions | Behavior is hidden in import-time code |
| Are security boundaries clear? | Untrusted input is validated or rejected | User content reaches rendering, files, or introspection unchecked |

## 🧩 Version Requirement Example

In a package, document the requirement in metadata:

```toml
[project]
name = "safereport"
version = "0.1.0"
requires-python = ">=3.14"
description = "Generate safe local HTML reports from validated data."
```

This does not replace runtime validation. Metadata helps installers and tools. Runtime checks help people who run files directly, use unusual environments, or need a clearer explanation.

## ⚠️ Common Mistakes

- Using new syntax in a file that claims to support older Python versions.
- Treating a successful local run as proof that every target environment supports the same features.
- Importing optional modules at the top of a CLI before showing a helpful error.
- Letting feature checks become tangled with business logic.
- Forgetting that syntax features such as t-strings cannot be conditionally imported in older interpreters.
- Assuming every CPython build has every optional module.

## 💡 Reminder

Version-specific code should be explicit. Make the requirement visible before the user hits a confusing failure.

## 🧼 Clean-Code Lens

- Keep compatibility checks small and side-effect free.
- Put version requirements in package metadata and documentation.
- Use clear feature names in diagnostics.
- Avoid clever fallbacks that silently change output quality.
- Prefer one well-tested path over many half-supported paths.
- Treat filesystem, compression, and rendering features as reliability-sensitive.

## 🧪 Practice Tasks

1. Write a `RuntimeFeatureReport` that also checks whether `pathlib.Path` has a `copy` attribute.
2. Add a function that returns a friendly one-line status message for a CLI `doctor` command.
3. Write tests for a report where all features are present and a report where compression is missing.
4. Draft a README paragraph that explains why the project requires Python 3.14.
5. Decide whether a missing `compression.zstd` module should stop the whole program or only disable archive output.

## ✅ Knowledge Check

1. Why is a new language feature not automatically the right choice for every project?
2. Why should package metadata and runtime diagnostics both mention Python requirements?
3. What is risky about silently changing behavior when a feature is missing?
4. Which Month 10 features interact with security or data-loss boundaries?
5. Why can t-string syntax not be used in files that must run on Python 3.13?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: hasattr(Path, "copy"), report field, Python 3.14 baseline
END

TASK 2
BEGIN
  CONSIDER: all clear message, missing feature list, CLI-friendly wording
END

TASK 3
BEGIN
  CONSIDER: pure function tests, no real imports required, expected messages
END

TASK 4
BEGIN
  CONSIDER: requires-python, t-strings, annotationlib, pathlib helpers, zstd
END

TASK 5
BEGIN
  CONSIDER: core report output versus optional archive, explicit warning
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: real problem, environment support, maintainability, metadata, diagnostics, rendering, files, compression, syntax parse failure
END
```

## 🔗 Resources

- [Python 3.14 What’s New](https://docs.python.org/3.14/whatsnew/3.14.html)
- [Python 3.14 Standard Library](https://docs.python.org/3.14/library/index.html)
- [Python Packaging User Guide: Writing your `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- Python 3.14 features are useful when they solve a clear problem.
- Version requirements belong in metadata, documentation, and helpful diagnostics.
- Optional capabilities should have explicit policy.
- New filesystem, compression, rendering, and introspection features need safety boundaries.
- Professional adoption is measured by maintainability, not novelty.
