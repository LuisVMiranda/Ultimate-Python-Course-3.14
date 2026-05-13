# Detecting GIL and Runtime Capabilities

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Inspect whether a Python build supports free threading.
- Distinguish build support from the current process's GIL state.
- Write defensive detection code that still runs on older or regular interpreters.
- Report runtime facts without exposing private system details.

## 🧠 Layman Explanation

Checking free-threaded support is like checking a car before a long trip. You do not assume the vehicle has the right tires, fuel, and mode just because it looks familiar. You inspect what is actually available.

Python has separate questions to ask: "Was this interpreter built with free-threaded support?" and "Is the GIL currently enabled in this running process?" A professional report keeps those answers separate.

> Key mental model: a free-threaded build is capability; the current GIL state is runtime behavior.

## 🌍 Why This Matters

Teams often run code on laptops, CI runners, containers, and production machines. If a script assumes a free-threaded build but the environment uses a normal build, the result may be confusing. If a C extension re-enables the GIL, a project can lose the behavior it expected.

| Check | What It Tells You | Why It Matters |
|---|---|---|
| `sysconfig.get_config_var("Py_GIL_DISABLED")` | Whether the build supports free threading. | Best for build-capability decisions. |
| `sys._is_gil_enabled()` | Whether the GIL is enabled in the current process, when available. | Best for runtime reporting. |
| `sys.flags.gil` | Command-line or environment GIL flag value. | Helps explain how the process was launched. |
| `python -VV` | Human-readable version/build string. | Useful in bug reports and CI logs. |

## 📚 Concept Walkthrough

Detection code should handle three realities:

1. The current interpreter may be a normal GIL-enabled build.
2. The current interpreter may be a free-threaded build running with the GIL enabled.
3. The current interpreter may be a free-threaded build running with the GIL disabled.

The third state is the one people usually mean when they say "free-threaded execution," but professional reports should not collapse the first two states into vague language.

## 💻 Code Example

This example prints a small runtime report. It avoids raw usernames, full paths, installed package lists, or private environment variables.

```python
from __future__ import annotations

import platform
import sys
import sysconfig
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class RuntimeConcurrencyReport:
    python_version: str
    implementation: str
    build_supports_free_threading: bool
    gil_enabled: bool | None
    gil_flag: int | None


def build_supports_free_threading() -> bool:
    return sysconfig.get_config_var("Py_GIL_DISABLED") == 1


def current_gil_enabled() -> bool | None:
    checker = getattr(sys, "_is_gil_enabled", None)
    if checker is None:
        return None
    return bool(checker())


def current_gil_flag() -> int | None:
    return getattr(sys.flags, "gil", None)


def collect_report() -> RuntimeConcurrencyReport:
    return RuntimeConcurrencyReport(
        python_version=platform.python_version(),
        implementation=platform.python_implementation(),
        build_supports_free_threading=build_supports_free_threading(),
        gil_enabled=current_gil_enabled(),
        gil_flag=current_gil_flag(),
    )


def explain_report(report: RuntimeConcurrencyReport) -> list[str]:
    notes: list[str] = []
    if report.build_supports_free_threading:
        notes.append("Build supports free threading.")
    else:
        notes.append("Build does not report free-threaded support.")

    if report.gil_enabled is True:
        notes.append("The GIL is currently enabled.")
    elif report.gil_enabled is False:
        notes.append("The GIL is currently disabled.")
    else:
        notes.append("This interpreter does not expose sys._is_gil_enabled().")

    if report.gil_flag is not None:
        notes.append(f"sys.flags.gil is {report.gil_flag}.")
    return notes


def main() -> None:
    report = collect_report()
    print(asdict(report))
    for note in explain_report(report):
        print(f"- {note}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Checking only the Python version and assuming that means free-threaded execution.
- Treating build capability and current GIL state as the same answer.
- Writing detection code that crashes when `_is_gil_enabled` is unavailable.
- Logging full environment dumps, installed package lists, or private machine paths in learner examples.
- Forgetting that an extension import may affect whether the GIL remains disabled.

## 💡 Reminder

Good runtime reports separate facts from conclusions.

## 🧼 Clean-Code Lens

- Wrap optional runtime features with `getattr()`.
- Return structured data before formatting text for humans.
- Keep privacy-sensitive machine details out of beginner reports.
- Make the detection function easy to unit test by keeping it small.
- Include uncertainty explicitly with `None` when a fact cannot be known.

## 🧪 Practice Tasks

1. Add a `mode_summary()` function that returns `"regular"`, `"free-threaded-gil-enabled"`, `"free-threaded-gil-disabled"`, or `"unknown"`.
2. Change the print output into JSON using `json.dumps()`.
3. Add a testable function that accepts a fake report and returns a warning list.
4. Explain why `platform.python_version()` alone is not enough.
5. Add a privacy note to the report output.

## ✅ Knowledge Check

1. What does `Py_GIL_DISABLED` describe?
2. What does `sys._is_gil_enabled()` describe?
3. Why should detection code use `getattr()` for newer runtime attributes?
4. Why is a normal Python 3.14 version string not enough proof of free-threaded execution?
5. What private information should a runtime report avoid collecting by default?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: build support, process state, optional API, version is not mode, privacy-safe report
  WATCH: separate capability from runtime behavior
END

PRACTICE
BEGIN
  DESIGN: summary function, JSON output, fake report tests
  INCLUDE: uncertainty and privacy note
  AVOID: full environment dumps and private paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: identifying free-threaded Python](https://docs.python.org/3.14/howto/free-threading-python.html#identifying-free-threaded-python)
- [Official Python 3.14 documentation: `sys.flags`](https://docs.python.org/3.14/library/sys.html#sys.flags)
- [Official Python 3.14 documentation: `sysconfig.get_config_var()`](https://docs.python.org/3.14/library/sysconfig.html#sysconfig.get_config_var)
- [Official Python 3.14 documentation: command-line and environment options](https://docs.python.org/3.14/using/cmdline.html)

## 🧭 Takeaways

- Free-threaded capability and current GIL state are related but different.
- Python 3.14 gives you runtime facts you can report defensively.
- Compatibility tools should keep uncertainty visible.
- Privacy-safe reporting is part of professional environment inspection.
