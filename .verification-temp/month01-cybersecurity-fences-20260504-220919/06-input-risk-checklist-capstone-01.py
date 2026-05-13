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
