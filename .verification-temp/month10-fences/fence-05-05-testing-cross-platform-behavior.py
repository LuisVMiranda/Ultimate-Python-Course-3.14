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
