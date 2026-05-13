# Triage Collector CLI Design

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a CLI for incident evidence collection.
- Validate incident IDs, severities, input folders, and output folders.
- Return meaningful exit codes.
- Keep parser logic separate from collector logic.

## 🧠 Layman Explanation

A CLI is the front desk of your tool. It asks for the right information, rejects unsafe requests, and gives the operator a clear result. During an incident, the front desk must be especially calm and strict.

The CLI should not make the collector harder to test. It should translate command-line text into a structured request, then pass that request into ordinary functions.

> Key mental model: the CLI is an adapter, not the whole application.

## 🌍 Why This Matters

Incident support tools are often run by people who are tired, rushed, or switching context. Good CLI design reduces mistakes with required arguments, limited choices, clear defaults, and exit codes that automation can understand.

This lesson keeps output local and fake. It prepares the final capstone without adding real service access.

## 📚 Concept Walkthrough

| CLI Concern | Professional Habit | Example |
|---|---|---|
| Required identity | Tie bundles to an incident | `--incident-id INC-2026-0504` |
| Severity choices | Avoid inconsistent labels | `--severity sev2` |
| Input folder | Scope collection | `--input-dir fixtures/incidents/checkout` |
| Output folder | Separate generated artifacts | `--output-dir bundles/INC-2026-0504` |
| Exit codes | Help scripts understand result | `0` success, `2` validation blocked |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import unittest
from dataclasses import dataclass
from pathlib import Path


SEVERITIES = {"sev1", "sev2", "sev3", "sev4"}


@dataclass(frozen=True)
class CollectorRequest:
    incident_id: str
    severity: str
    input_dir: Path
    output_dir: Path
    max_bytes: int


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="triage-collector",
        description="Collect a bounded, redacted incident evidence bundle.",
        suggest_on_error=True,
    )
    parser.add_argument("--incident-id", required=True)
    parser.add_argument("--severity", choices=sorted(SEVERITIES), required=True)
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--max-bytes", type=int, default=65536)
    return parser


def request_from_args(argv: list[str]) -> CollectorRequest:
    args = build_parser().parse_args(argv)
    return CollectorRequest(
        incident_id=args.incident_id,
        severity=args.severity,
        input_dir=Path(args.input_dir),
        output_dir=Path(args.output_dir),
        max_bytes=args.max_bytes,
    )


def validate_request(request: CollectorRequest) -> list[str]:
    errors: list[str] = []
    if not request.incident_id.startswith("INC-"):
        errors.append("incident-id must start with INC-")
    if request.severity not in SEVERITIES:
        errors.append("severity is not supported")
    if request.max_bytes < 1024:
        errors.append("max-bytes must be at least 1024")
    if request.input_dir.resolve() == request.output_dir.resolve():
        errors.append("input-dir and output-dir must be different")
    if request.output_dir.resolve() in request.input_dir.resolve().parents:
        errors.append("output-dir must not be inside input-dir")
    return errors


def run_cli(argv: list[str]) -> int:
    request = request_from_args(argv)
    errors = validate_request(request)
    if errors:
        return 2
    return 0


class CollectorCliTests(unittest.TestCase):
    def test_valid_request_passes(self) -> None:
        exit_code = run_cli(
            [
                "--incident-id", "INC-2026-0504",
                "--severity", "sev2",
                "--input-dir", ".verification-temp/month10-cli/input",
                "--output-dir", ".verification-temp/month10-cli/output",
            ]
        )
        self.assertEqual(exit_code, 0)

    def test_rejects_same_input_and_output(self) -> None:
        request = CollectorRequest(
            incident_id="INC-2026-0504",
            severity="sev3",
            input_dir=Path(".verification-temp/month10-cli/same"),
            output_dir=Path(".verification-temp/month10-cli/same"),
            max_bytes=4096,
        )
        self.assertIn("input-dir and output-dir must be different", validate_request(request))

    def test_rejects_tiny_size_limit(self) -> None:
        request = CollectorRequest(
            incident_id="INC-2026-0504",
            severity="sev3",
            input_dir=Path("input"),
            output_dir=Path("output"),
            max_bytes=10,
        )
        self.assertIn("max-bytes must be at least 1024", validate_request(request))


if __name__ == "__main__":
    unittest.main()
```

Python 3.14's `argparse` includes parser quality-of-life options such as `suggest_on_error`, which can help operators recover from mistyped choices. The deeper safety still belongs in your own validation functions.

## ⚠️ Common Mistakes

- Placing collection logic directly inside `parse_args`.
- Accepting output paths inside input folders, which can package generated bundles on reruns.
- Using vague exit codes that CI, schedulers, or shell scripts cannot interpret.
- Allowing tiny size limits that create misleading empty bundles.
- Depending on shell aliases or local machine state during incident practice.

## 💡 Reminder

The CLI should make safe behavior easy to request and unsafe behavior hard to express.

## 🧼 Clean-Code Lens

- Keep the parser, request model, validation, and runner separate.
- Use `choices` for controlled vocabularies.
- Return exit codes instead of calling `sys.exit` deep inside business logic.
- Keep defaults visible and documented.
- Validate path relationships before writing output.

## 🧪 Practice Tasks

1. Add `--include-debug` as a boolean flag but keep it disabled by default.
2. Add exit code `3` for collection failures after validation succeeds.
3. Add a `--dry-run` mode that validates and reports planned files without writing.
4. Add a test for unsupported severities through `argparse`.
5. Write a short help example for a `sev3` incident.

## ✅ Knowledge Check

1. Why is the CLI called an adapter?
2. What does `choices` protect against?
3. Why should output not live inside the input folder?
4. Why are exit codes useful for incident support tools?
5. Why is `suggest_on_error` not a replacement for validation?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: text input to structured request, controlled vocabulary
  CONSIDER: rerun safety, packaging recursion, shell automation
  WATCH: argparse improves operator experience but business rules stay in code
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Creating command line tools](https://packaging.python.org/en/latest/guides/creating-command-line-tools/)

## 🧭 Takeaways

- A professional CLI turns rushed operator input into a validated request.
- Parser rules and business validation work together.
- Safe path layout prevents confusing or recursive evidence bundles.

