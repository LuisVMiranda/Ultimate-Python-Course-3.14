# Platform Branches And Feature Detection

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose between platform detection and capability detection.
- Keep platform-specific branches small and easy to review.
- Represent operating-system facts with a data class.
- Build output plans without using shell-specific commands.
- Explain why broad platform assumptions can become bugs.

## 🧠 Layman Explanation

Platform branching is like choosing shoes for the weather. You do not rewrite your whole day because it is raining. You make the small decision that actually depends on rain.

> Key mental model: branch only where behavior truly differs, then return to shared logic.

## 🌍 Why This Matters

Some automation decisions really are platform-specific. Cache folders, script launch instructions, executable suffixes, and filesystem conventions may differ. But many decisions are capability-specific: "Is this tool available?" is usually better than "Is this Linux?"

Professional scripts make the difference visible. They do not scatter `if Windows` checks everywhere.

## 📚 Concept Walkthrough

| Decision Type | Better Question | Example |
|---|---|---|
| Platform-specific | Which OS convention applies? | Choose a default cache folder name. |
| Capability-specific | Is this feature available? | Check whether `git` exists. |
| Policy-specific | What does the team allow? | Block shell-specific commands. |
| Report-specific | What evidence is safe to store? | Record `Windows` or `Linux`, not the username. |
| Test-specific | Which branch must be proven? | Inject fake facts for each OS. |

## 💻 Code Example

This example builds a portable execution plan. It does not run shell commands. It only decides what the utility should do.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


SUPPORTED_SYSTEMS = {"Windows", "Linux"}


@dataclass(frozen=True)
class PlatformFacts:
    system: str
    has_git: bool
    python_name: str


@dataclass(frozen=True)
class UtilityPlan:
    status: str
    cache_subdir: str
    notes: tuple[str, ...]


def choose_cache_subdir(facts: PlatformFacts) -> str:
    if facts.system == "Windows":
        return "AppDataLocalStyleCache"
    if facts.system == "Linux":
        return ".cache-style"
    return "portable-cache"


def build_utility_plan(facts: PlatformFacts, workspace: Path) -> UtilityPlan:
    notes: list[str] = []
    if facts.system not in SUPPORTED_SYSTEMS:
        return UtilityPlan("unsupported", "portable-cache", ("Unsupported operating system",))

    if not workspace.exists():
        return UtilityPlan("blocked", choose_cache_subdir(facts), ("Workspace does not exist",))

    if facts.has_git:
        notes.append("Git-dependent review steps are available.")
    else:
        notes.append("Git is unavailable; use filesystem-only checks.")

    notes.append(f"Use current Python launcher: {facts.python_name}")
    return UtilityPlan("ready", choose_cache_subdir(facts), tuple(notes))


if __name__ == "__main__":
    windows = PlatformFacts(system="Windows", has_git=True, python_name="python.exe")
    linux = PlatformFacts(system="Linux", has_git=False, python_name="python")
    print(build_utility_plan(windows, Path.cwd()))
    print(build_utility_plan(linux, Path.cwd()))
```

The logic keeps platform-specific decisions small. The rest of the script can read a `UtilityPlan` instead of repeatedly asking which operating system is running.

## ⚠️ Common Mistakes

- Writing separate programs for Windows and Linux when only one function differs.
- Assuming a tool exists because the operating system is Linux.
- Assuming a path convention proves the system is Windows.
- Letting unsupported platforms fail with confusing stack traces.
- Branching on platform when a capability check would be clearer.

## 💡 Reminder

Use platform checks for conventions and capability checks for available tools.

## 🧼 Clean-Code Lens

- Keep supported-system policy in one obvious place.
- Return plans or decisions instead of performing side effects immediately.
- Make unsupported systems explicit.
- Keep notes safe and short.
- Pass platform facts into functions so tests can simulate both branches.

## 🧪 Practice Tasks

1. Add `"Darwin"` as an unsupported-but-recognized system with a clear note.
2. Add a `has_tar` field and include it in the plan notes.
3. Change `choose_cache_subdir` to return `"cache"` for unknown systems.
4. Write two fake fact objects and compare their plans.
5. Explain when a capability check should replace a platform branch.

## ✅ Knowledge Check

1. What is the difference between platform detection and feature detection?
2. Why does `build_utility_plan` return a plan instead of running commands?
3. Why should unsupported platforms produce a clear status?
4. What risk appears when a script assumes Linux always has a specific command?
5. Why are small platform branches easier to review?

## 🔑 Answer-Key Pointers

```text
CHECKS
BEGIN
  CONSIDER: convention vs capability, UtilityPlan, unsupported status, fake facts
  WATCH: scattered branches, hidden side effects, command assumptions
END
```

## 🔗 Resources

- [Official Python 3.14 `platform` documentation](https://docs.python.org/3.14/library/platform.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Branch only where behavior really differs.
- Capability checks are often more accurate than OS guesses.
- Planning functions make cross-platform behavior easier to test.
