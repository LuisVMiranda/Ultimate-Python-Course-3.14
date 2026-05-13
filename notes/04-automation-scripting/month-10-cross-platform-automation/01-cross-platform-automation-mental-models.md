# Cross-Platform Automation Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a script that works on one operating system can fail on another.
- Identify common Windows/Linux differences before writing automation.
- Collect safe platform facts with Python's standard library.
- Avoid using platform detection as an excuse for messy branching.
- Describe why cross-platform behavior needs tests.

## 🧠 Layman Explanation

A cross-platform script is like a travel adapter. The goal is not to change electricity itself. The goal is to understand the shape of each outlet and connect safely.

> Key mental model: portable automation adapts at the edges and keeps the core logic the same.

## 🌍 Why This Matters

Real automation often moves between a developer laptop, a Linux server, a Windows workstation, and a CI runner. A script that assumes one path separator, one shell, one text encoding, or one executable name can break at the worst time.

Professional automation names those assumptions. It collects platform facts, chooses safe defaults, and tests the behavior that changes by operating system.

## 📚 Concept Walkthrough

| Difference | Plain Meaning | Professional Habit |
|---|---|---|
| Path syntax | Windows and Linux display paths differently | Use `pathlib.Path`, not string joins. |
| Shell commands | `dir` and `ls` are not the same program | Prefer Python APIs before shell commands. |
| Executable names | Tools may be named differently or missing | Discover tools with `shutil.which()`. |
| Line endings | Text files may use different newline conventions | Write with explicit encoding and stable newlines. |
| Environment variables | Names and values can differ by machine | Validate required configuration. |

## 💻 Code Example

This example gathers a small, safe platform profile. It avoids printing a full machine name or home directory because those details may be private in logs.

```python
from __future__ import annotations

import platform
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class PlatformProfile:
    system: str
    python_version: str
    implementation: str
    is_64bit: bool


def collect_platform_profile() -> PlatformProfile:
    return PlatformProfile(
        system=platform.system() or "Unknown",
        python_version=platform.python_version(),
        implementation=platform.python_implementation(),
        is_64bit=sys.maxsize > 2**32,
    )


def summarize_profile(profile: PlatformProfile) -> str:
    bitness = "64-bit" if profile.is_64bit else "32-bit"
    return (
        f"{profile.implementation} {profile.python_version} "
        f"on {profile.system} ({bitness})"
    )


if __name__ == "__main__":
    profile = collect_platform_profile()
    print(summarize_profile(profile))
    print(asdict(profile))
```

The profile is intentionally small. It gives the script enough information to make decisions without turning logs into a map of the user's computer.

## ⚠️ Common Mistakes

- Treating "works on my machine" as evidence of portability.
- Checking `platform.system()` in every function instead of collecting facts once.
- Logging full local paths, usernames, hostnames, or environment values.
- Using shell commands for work that Python can do directly.
- Testing only on the machine that wrote the script.

## 💡 Reminder

Collect platform facts at the boundary, then pass simple data into the rest of the program.

## 🧼 Clean-Code Lens

- Keep platform detection in one small function.
- Use data classes for facts that other functions need.
- Prefer capability checks over broad assumptions.
- Keep private machine details out of reports.
- Write branch logic that can be tested with fake platform facts.

## 🧪 Practice Tasks

1. Add a `machine` field, then explain why it might be too detailed for public logs.
2. Change `summarize_profile` so it returns `"Unknown OS"` for an empty system value.
3. Write a function that returns `True` only for supported systems: Windows and Linux.
4. Create two fake `PlatformProfile` values and print their summaries.
5. Explain which platform facts are safe for a team report and which should stay local.

## ✅ Knowledge Check

1. Why should platform detection happen near the edge of the program?
2. What is a path separator, and why should automation avoid depending on it?
3. Why is a shell command less portable than a Python standard-library call?
4. What privacy risk appears when scripts log too much platform detail?
5. Why should platform branches be testable with fake facts?

## 🔑 Answer-Key Pointers

```text
CHECKS
BEGIN
  CONSIDER: boundary detection, pathlib, shell differences, privacy, fake facts
  WATCH: scattered platform checks, full host details, untested branches
END
```

## 🔗 Resources

- [Official Python 3.14 `platform` documentation](https://docs.python.org/3.14/library/platform.html)
- [Official Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Official Python 3.14 `os` documentation](https://docs.python.org/3.14/library/os.html)

## 🧭 Takeaways

- Cross-platform automation is planned, not accidental.
- Platform facts should be small, explicit, and safe to record.
- The best script keeps most logic platform-neutral and tests the edges.
