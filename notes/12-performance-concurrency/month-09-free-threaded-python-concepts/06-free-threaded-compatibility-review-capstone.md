# Free-Threaded Compatibility Review Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local compatibility review tool for free-threaded Python adoption.
- Combine runtime facts, shared-state findings, and dependency-risk findings.
- Write a privacy-safe JSON report under `generated/`.
- Run deterministic tests without requiring a free-threaded interpreter.

## 🧠 Layman Explanation

This capstone is a checklist assistant. It does not decide that your project is safe. It gathers the questions a careful engineer should ask: What runtime am I on? Which shared objects are risky? Which dependencies need compatibility review? What should the team do next?

> Key mental model: a compatibility report is a map of risks, not a permission slip.

## 🌍 Why This Matters

Adopting free-threaded Python affects code, dependencies, tests, deployment, and performance expectations. A professional team needs a repeatable review artifact before experimenting in CI or production. That artifact should be local, privacy-aware, and honest about unknowns.

| Review Area | Capstone Behavior | Professional Reason |
|---|---|---|
| Runtime facts | Reports build support, GIL state, and GIL flag when available. | Prevents mode confusion. |
| Shared state | Flags mutable threaded values without explicit protection. | Finds likely correctness bugs. |
| Dependencies | Flags binary-extension and unknown compatibility risks. | Avoids hidden runtime surprises. |
| Output safety | Writes under `generated/month09-free-threaded-review/`. | Keeps course artifacts contained. |
| Tests | Uses deterministic `unittest` checks. | Keeps validation possible on regular Python builds. |

## 📚 Concept Walkthrough

The tool uses fictional project metadata. It does not scan your private source tree, import arbitrary packages, call the network, run shell commands, or inspect real environment secrets. That is intentional. The goal is to teach the review architecture safely before a learner adapts it to a real repository.

## 💻 Code Example: Complete Capstone

Save this as `free_threaded_review.py`. Run the demo with `python free_threaded_review.py`. Run tests with `python free_threaded_review.py --test`.

```python
from __future__ import annotations

import argparse
import json
import platform
import sys
import sysconfig
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class RuntimeFacts:
    python_version: str
    implementation: str
    build_supports_free_threading: bool
    gil_enabled: bool | None
    gil_flag: int | None


@dataclass(frozen=True)
class SharedStateFinding:
    name: str
    mutable: bool
    touched_by_threads: bool
    protected_by_lock: bool


@dataclass(frozen=True)
class DependencyFinding:
    name: str
    category: str
    free_threaded_status: str
    used_in_threads: bool


def collect_runtime_facts() -> RuntimeFacts:
    checker = getattr(sys, "_is_gil_enabled", None)
    return RuntimeFacts(
        python_version=platform.python_version(),
        implementation=platform.python_implementation(),
        build_supports_free_threading=sysconfig.get_config_var("Py_GIL_DISABLED") == 1,
        gil_enabled=None if checker is None else bool(checker()),
        gil_flag=getattr(sys.flags, "gil", None),
    )


def risk_for_shared_state(finding: SharedStateFinding) -> str:
    if not finding.touched_by_threads:
        return "low"
    if not finding.mutable:
        return "low"
    if finding.protected_by_lock:
        return "medium"
    return "high"


def risk_for_dependency(finding: DependencyFinding) -> str:
    category = finding.category.lower()
    status = finding.free_threaded_status.lower()
    if not finding.used_in_threads:
        return "low"
    if status == "supported":
        return "low"
    if category == "binary-extension":
        return "high"
    return "medium"


def build_runtime_notes(facts: RuntimeFacts) -> list[str]:
    notes: list[str] = []
    if facts.build_supports_free_threading:
        notes.append("Build reports free-threaded support.")
    else:
        notes.append("Build does not report free-threaded support.")

    if facts.gil_enabled is True:
        notes.append("GIL is currently enabled.")
    elif facts.gil_enabled is False:
        notes.append("GIL is currently disabled.")
    else:
        notes.append("GIL runtime state is unavailable on this interpreter.")
    return notes


def count_risks(risks: list[str]) -> dict[str, int]:
    return {
        "low": risks.count("low"),
        "medium": risks.count("medium"),
        "high": risks.count("high"),
    }


def build_report(
    runtime: RuntimeFacts,
    shared_state: list[SharedStateFinding],
    dependencies: list[DependencyFinding],
) -> dict[str, Any]:
    shared_entries = [
        {"risk": risk_for_shared_state(finding), **asdict(finding)}
        for finding in shared_state
    ]
    dependency_entries = [
        {"risk": risk_for_dependency(finding), **asdict(finding)}
        for finding in dependencies
    ]
    risks = [entry["risk"] for entry in shared_entries + dependency_entries]
    high_risk_names = [
        entry["name"] for entry in shared_entries + dependency_entries if entry["risk"] == "high"
    ]
    return {
        "runtime": asdict(runtime),
        "runtime_notes": build_runtime_notes(runtime),
        "summary": {
            "shared_state_items": len(shared_entries),
            "dependencies": len(dependency_entries),
            "risk_counts": count_risks(risks),
            "ready_for_production_switch": False,
        },
        "shared_state": shared_entries,
        "dependencies": dependency_entries,
        "recommended_next_steps": build_next_steps(high_risk_names),
        "privacy_note": "Report uses fictional project metadata and does not scan private source files.",
        "performance_note": "Run workload-specific benchmarks before claiming threaded speedups.",
    }


def build_next_steps(high_risk_names: list[str]) -> list[str]:
    if not high_risk_names:
        return [
            "Run the existing test suite on the target runtime.",
            "Benchmark representative workloads before changing deployment mode.",
            "Recheck dependency support after upgrades.",
        ]
    joined = ", ".join(sorted(high_risk_names))
    return [
        f"Resolve high-risk compatibility findings: {joined}.",
        "Add deterministic tests around shared-state behavior.",
        "Verify dependency free-threaded support from official package sources.",
    ]


def safe_generated_output(path: Path) -> Path:
    generated_root = Path("generated").resolve()
    resolved = path.resolve()
    if generated_root != resolved and generated_root not in resolved.parents:
        raise ValueError("output path must stay under generated/")
    return resolved


def write_report(path: Path, report: dict[str, Any]) -> None:
    output_path = safe_generated_output(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def demo_shared_state() -> list[SharedStateFinding]:
    return [
        SharedStateFinding("immutable_settings", False, True, False),
        SharedStateFinding("status_counter", True, True, True),
        SharedStateFinding("module_cache", True, True, False),
        SharedStateFinding("startup_config", True, False, False),
    ]


def demo_dependencies() -> list[DependencyFinding]:
    return [
        DependencyFinding("fictional-template-engine", "pure-python", "supported", True),
        DependencyFinding("fictional-fast-parser", "binary-extension", "unknown", True),
        DependencyFinding("fictional-theme-pack", "pure-python", "unknown", False),
    ]


def run_app(args: argparse.Namespace) -> Path:
    report = build_report(collect_runtime_facts(), demo_shared_state(), demo_dependencies())
    output = Path(args.output)
    write_report(output, report)
    return output


class CapstoneTests(unittest.TestCase):
    def test_shared_state_risk_high_when_mutable_unprotected_and_threaded(self) -> None:
        finding = SharedStateFinding("cache", True, True, False)
        self.assertEqual(risk_for_shared_state(finding), "high")

    def test_shared_state_risk_low_when_not_threaded(self) -> None:
        finding = SharedStateFinding("startup", True, False, False)
        self.assertEqual(risk_for_shared_state(finding), "low")

    def test_dependency_risk_high_for_threaded_unknown_binary_extension(self) -> None:
        finding = DependencyFinding("fast", "binary-extension", "unknown", True)
        self.assertEqual(risk_for_dependency(finding), "high")

    def test_report_marks_not_ready_for_production_switch(self) -> None:
        runtime = RuntimeFacts("3.14.0", "CPython", False, None, None)
        report = build_report(runtime, demo_shared_state(), demo_dependencies())
        self.assertFalse(report["summary"]["ready_for_production_switch"])
        self.assertGreater(report["summary"]["risk_counts"]["high"], 0)

    def test_report_does_not_include_private_scan_claim(self) -> None:
        runtime = RuntimeFacts("3.14.0", "CPython", False, None, None)
        report = build_report(runtime, demo_shared_state(), demo_dependencies())
        encoded = json.dumps(report)
        self.assertIn("fictional", encoded)
        self.assertNotIn("C:\\\\Users", encoded)

    def test_safe_generated_output_rejects_external_path(self) -> None:
        with self.assertRaises(ValueError):
            safe_generated_output(Path("../outside-report.json"))

    def test_app_writes_report_under_generated(self) -> None:
        output = Path("generated/month09-free-threaded-review/test-report.json")
        if output.exists():
            output.unlink()
        written = run_app(argparse.Namespace(output=output))
        report = json.loads(written.read_text(encoding="utf-8"))
        self.assertIn("runtime_notes", report)
        self.assertIn("recommended_next_steps", report)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Review fictional free-threaded Python compatibility risks.")
    parser.add_argument("--output", default="generated/month09-free-threaded-review/report.json")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["capstone-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return

    output = run_app(args)
    print(f"Wrote free-threaded compatibility review to {output}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating a compatibility report as approval to change production runtime mode.
- Scanning private source folders and writing sensitive names into a shared artifact.
- Importing real dependencies inside a beginner compatibility scanner.
- Marking unknown dependency status as low risk.
- Claiming threaded speedups before benchmarking representative workloads.
- Forgetting to add tests around shared-state behavior.

## 💡 Reminder

The capstone's job is to make risks visible, not to hide uncertainty.

## 🧼 Clean-Code Lens

- Keep runtime collection, risk classification, report building, and writing separate.
- Use dataclasses for review records so findings stay structured.
- Keep generated output inside a known folder.
- Make readiness conservative by default.
- Use deterministic tests that pass on normal and free-threaded builds.

## 🧪 Practice Tasks

1. Add a `review_owner` field to shared-state findings.
2. Add a `review_url` field to dependency findings and reject blank URLs for threaded dependencies.
3. Add a command-line option that writes Markdown as well as JSON.
4. Add a test proving unknown threaded dependencies are never low risk.
5. Replace fictional metadata with a small hand-written record for one of your practice projects, without scanning private files automatically.

## ✅ Knowledge Check

1. Why does the report keep `ready_for_production_switch` set to `False`?
2. Which three categories of information does the capstone combine?
3. Why does the scanner use fictional metadata by default?
4. Why are deterministic tests useful even without a free-threaded interpreter?
5. What should a team do after resolving high-risk findings?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: conservative readiness, runtime shared-state dependencies, privacy, deterministic tests, benchmark and CI next
  WATCH: report is not approval
END

PRACTICE
BEGIN
  ADD: owner, review_url, markdown output
  VERIFY: unknown threaded dependency not low
  ADAPT: hand-written safe project metadata only
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: Python support for free threading](https://docs.python.org/3.14/howto/free-threading-python.html)
- [Official Python 3.14 documentation: `sys`](https://docs.python.org/3.14/library/sys.html)
- [Official Python 3.14 documentation: `sysconfig`](https://docs.python.org/3.14/library/sysconfig.html)
- [Official Python 3.14 documentation: `threading`](https://docs.python.org/3.14/library/threading.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Free-threaded adoption needs a compatibility review before deployment changes.
- Runtime facts, shared-state risks, and dependency risks belong in one report.
- Privacy-safe local metadata is enough to teach the workflow.
- Conservative readiness language protects learners from overclaiming.
