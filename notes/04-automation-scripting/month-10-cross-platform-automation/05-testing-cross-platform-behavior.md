# Testing Cross-Platform Behavior

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test Windows and Linux branches without changing machines.
- Inject platform facts instead of patching global state everywhere.
- Assert path, config, and reporting behavior with `unittest`.
- Keep filesystem tests inside a workspace-local folder.
- Explain why cross-platform tests should verify behavior, not just syntax.

## 🧠 Layman Explanation

Testing cross-platform behavior is like rehearsing both doors in a building. You do not need to move the whole building. You need a safe way to prove each door opens correctly.

> Key mental model: simulate the platform facts; do not simulate the whole operating system.

## 🌍 Why This Matters

Many teams write automation on one operating system and run it on another. If tests only use the current machine's real platform, half the decision logic may never run until production or CI.

Professional tests pass fake facts into small functions. They also avoid deleting, moving, or scanning uncontrolled folders.

## 📚 Concept Walkthrough

| Test Target | Safer Test Style | Reason |
|---|---|---|
| Platform branch | Inject fake `PlatformFacts` | Runs on any developer machine. |
| Path output | Use workspace-local temp folders | Avoids touching private files. |
| Environment config | Pass fake dictionaries | Avoids depending on real shell settings. |
| Reports | Parse generated JSON/text | Verifies output contracts. |
| Unsupported systems | Assert clear blocked status | Prevents confusing runtime failures. |

## 💻 Code Example

This example tests a small cross-platform cache decision and report writer.

```python
from __future__ import annotations

import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlatformFacts:
    system: str
    cache_home: str | None = None


@dataclass(frozen=True)
class CacheDecision:
    status: str
    relative_cache_dir: str
    reason: str


def decide_cache_dir(facts: PlatformFacts) -> CacheDecision:
    if facts.system == "Windows":
        return CacheDecision("ok", "automation-cache", "Use workspace cache on Windows examples.")
    if facts.system == "Linux":
        if facts.cache_home:
            return CacheDecision("ok", "automation-cache", "Respect explicit cache configuration.")
        return CacheDecision("ok", ".automation-cache", "Use hidden workspace cache on Linux examples.")
    return CacheDecision("blocked", "automation-cache", "Unsupported operating system.")


def write_cache_decision(workspace: Path, decision: CacheDecision) -> Path:
    report = workspace / "reports" / "cache-decision.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(asdict(decision), indent=2), encoding="utf-8", newline="\n")
    return report


class CrossPlatformTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "month10-cross-platform-tests"
        self.workspace.mkdir(parents=True, exist_ok=True)

    def test_windows_cache_decision(self) -> None:
        decision = decide_cache_dir(PlatformFacts(system="Windows"))

        self.assertEqual(decision.status, "ok")
        self.assertEqual(decision.relative_cache_dir, "automation-cache")

    def test_linux_cache_decision(self) -> None:
        decision = decide_cache_dir(PlatformFacts(system="Linux"))

        self.assertEqual(decision.status, "ok")
        self.assertEqual(decision.relative_cache_dir, ".automation-cache")

    def test_unsupported_system_is_blocked(self) -> None:
        decision = decide_cache_dir(PlatformFacts(system="Plan9"))

        self.assertEqual(decision.status, "blocked")
        self.assertIn("Unsupported", decision.reason)

    def test_report_contract(self) -> None:
        decision = decide_cache_dir(PlatformFacts(system="Linux"))
        report_path = write_cache_decision(self.workspace, decision)
        loaded = json.loads(report_path.read_text(encoding="utf-8"))

        self.assertEqual(loaded["status"], "ok")
        self.assertEqual(loaded["relative_cache_dir"], ".automation-cache")


if __name__ == "__main__":
    unittest.main()
```

These tests do not prove every kernel detail. They prove your program's promised decisions for each platform branch.

## ⚠️ Common Mistakes

- Waiting for CI to discover all platform bugs.
- Patching `platform.system()` across many tests instead of injecting facts.
- Testing real home directories or system temp folders when a workspace folder is enough.
- Verifying only that code runs, not that the right branch was chosen.
- Skipping unsupported-platform tests because the current machine is supported.

## 💡 Reminder

Good cross-platform tests verify your decisions, not the operating system's internals.

## 🧼 Clean-Code Lens

- Put platform facts in small data objects.
- Keep branch functions pure when possible.
- Use `setUp()` to create safe local workspaces.
- Parse generated reports instead of comparing loose text.
- Test supported and unsupported cases.

## 🧪 Practice Tasks

1. Add a test for Linux with `cache_home="/tmp/cache"`.
2. Add a field named `created_by` to the JSON report.
3. Add a test that confirms unsupported systems still write a report.
4. Replace one string status with a constant and update the tests.
5. Explain why tests should not require the real user's home directory.

## ✅ Knowledge Check

1. Why is injected platform data easier to test than direct global calls?
2. What does the Windows test prove?
3. Why should unsupported systems be tested?
4. Why does the report test load JSON instead of searching raw text?
5. What makes workspace-local filesystem tests safer?

## 🔑 Answer-Key Pointers

```text
CHECKS
BEGIN
  CONSIDER: fake PlatformFacts, pure decision function, workspace reports, JSON contract
  WATCH: real machine dependency, home-directory writes, branch coverage gaps
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Cross-platform tests should simulate platform facts.
- Filesystem tests belong in controlled local workspaces.
- Output contracts are stronger when tests parse the generated format.
