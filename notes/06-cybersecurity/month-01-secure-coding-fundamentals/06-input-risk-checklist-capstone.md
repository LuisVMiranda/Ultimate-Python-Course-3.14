# 06 - Input Risk Checklist Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine trust-boundary, validation, path, logging, and redaction habits.
- Build a small defensive checklist tool.
- Write JSON evidence for a code review.
- Add tests for risky input classification.
- Explain how this capstone supports a cybersecurity portfolio.

## 🧠 Layman Explanation

A checklist is a way to slow down before a risky step. Pilots, nurses, mechanics, and security teams use checklists because memory is not enough when mistakes matter.

An input risk checklist helps a Python developer ask consistent questions before using data in a powerful place.

> Mental model: a checklist turns "I think it is fine" into reviewable evidence.

## 🌍 Why This Matters

In real work, security review often starts with a practical question: "Where does untrusted data enter, and what can it affect?" A beginner who can answer that clearly is already working like a professional. This capstone creates a small artifact you can show in a portfolio: a defensive tool with clear scope, tests, and readable output.

## 📚 Concept Walkthrough

| Checklist Item | Question | Example Finding |
|---|---|---|
| Source | Where does the data come from? | User-provided CLI value |
| Intended use | What will it control? | Output file path |
| Validation | What proves it is acceptable? | Allowlist and length rule |
| Sensitivity | Could it contain secrets or private data? | Token-like value |
| Evidence | What can a reviewer inspect? | JSON report and tests |

The capstone is intentionally local-only. It does not scan networks, attack services, or inspect systems without authorization.

## 💻 Code Example

```python
import argparse
import json
import re
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


HIGH_CARE_USES = {"path", "shell", "database", "html", "auth", "log"}
UNTRUSTED_SOURCES = {"user", "file", "api", "environment", "log"}
SECRET_PATTERN = re.compile(r"(?i)(token|password|secret|api[_-]?key)")


@dataclass(frozen=True)
class InputReview:
    name: str
    source: str
    intended_use: str
    example: str
    findings: list[str]
    recommended_controls: list[str]


def review_input(name: str, source: str, intended_use: str, example: str) -> InputReview:
    findings: list[str] = []
    controls: list[str] = []

    clean_source = source.strip().lower()
    clean_use = intended_use.strip().lower()

    if clean_source in UNTRUSTED_SOURCES:
        findings.append("Untrusted boundary.")
        controls.append("Validate before use.")

    if clean_use in HIGH_CARE_USES:
        findings.append(f"High-care use: {clean_use}.")
        controls.append("Add allowlist, length limit, and rejected-value tests.")

    if SECRET_PATTERN.search(name) or SECRET_PATTERN.search(example):
        findings.append("Sensitive-looking value.")
        controls.append("Redact from logs and reports.")

    if len(example) > 80:
        findings.append("Large sample value.")
        controls.append("Set a maximum accepted length.")

    if ".." in example or "/" in example or "\\" in example:
        findings.append("Path-like content.")
        controls.append("Resolve inside an allowed workspace before file use.")

    if not findings:
        findings.append("No obvious high-risk signal.")
        controls.append("Document expected format and owner.")

    return InputReview(name, clean_source, clean_use, example, findings, controls)


def write_reviews(reviews: list[InputReview], destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(review) for review in reviews]
    destination.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a local input risk checklist.")
    parser.add_argument("--name", required=True)
    parser.add_argument("--source", required=True, choices=sorted(UNTRUSTED_SOURCES | {"constant"}))
    parser.add_argument("--use", required=True, choices=sorted(HIGH_CARE_USES | {"display", "calculation"}))
    parser.add_argument("--example", required=True)
    parser.add_argument("--output", default="input-risk-report.json")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    review = review_input(args.name, args.source, args.use, args.example)
    path = write_reviews([review], Path(args.output))
    print(f"Wrote {path}")
    return 0


class InputRiskChecklistTests(unittest.TestCase):
    def test_flags_path_like_user_input(self) -> None:
        review = review_input("report", "user", "path", "../secret.txt")
        self.assertIn("Path-like content.", review.findings)
        self.assertTrue(any("workspace" in control for control in review.recommended_controls))

    def test_flags_sensitive_names(self) -> None:
        review = review_input("api_key", "environment", "log", "abc123")
        self.assertIn("Sensitive-looking value.", review.findings)

    def test_low_risk_constant_still_gets_documentation_control(self) -> None:
        review = review_input("theme", "constant", "display", "light")
        self.assertIn("Document expected format and owner.", review.recommended_controls)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]])
    else:
        raise SystemExit(main())
```

To run the tests after placing the code in a file, temporarily replace the last line with:

```text
if __name__ == "__main__":
    unittest.main()
```

Keep that testing change in a practice copy, not in a production command-line script.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts the Checklist | Better Approach |
|---|---|---|
| Treating the checklist as a scanner | Encourages unauthorized probing | Keep it local and review-based |
| Producing vague findings | Teammates cannot act | Write specific recommended controls |
| Forgetting tests | Rules become opinions | Test important risk cases |
| Logging raw examples | Report may leak secrets | Redact or summarize when needed |
| Making every input critical | Review loses priority | Separate high-care and ordinary fields |

## 💡 Reminder

The capstone is successful when a teammate can read the report and understand what to validate before the data reaches a risky place.

## 🧼 Clean-Code Lens

- Keep rule evaluation in `review_input()`.
- Keep output writing in `write_reviews()`.
- Keep CLI parsing in `build_parser()`.
- Use data classes for readable evidence records.
- Add tests for the rules most likely to break.

## 🧪 Practice Tasks

1. Add a `finance` intended use and explain why it should be high-care.
2. Add a redacted report mode that replaces sensitive examples with `[REDACTED]`.
3. Add a test for a very long example value.
4. Write a README paragraph explaining the tool's ethical scope.
5. Create three sample reviews for a web signup form.

## ✅ Knowledge Check

1. What does the input risk checklist produce?
2. Why does the tool avoid live-system scanning?
3. Why are recommended controls better than vague warnings?
4. Why should the CLI parser restrict choices?
5. How do tests make the checklist more trustworthy?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: high-care use, redaction, long input, ethical scope, sample reviews
  WATCH: no live probing, no full solution copying, no raw secret output
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: JSON evidence, authorization, actionable controls, allowlisted choices, regression proof
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## 🧭 Takeaways

- A checklist makes risk review repeatable.
- Inputs should be judged by source, intended use, sensitivity, and controls.
- Defensive tools should be local, authorized, and evidence-focused.
- Tests turn security rules into maintainable behavior.
- This capstone is a portfolio-ready foundation for later secure-coding work.
