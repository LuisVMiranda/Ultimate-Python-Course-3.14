from __future__ import annotations

import re
import unittest
from pathlib import Path


SECRET_RE = re.compile(r"(?i)(token|password|api[_-]?key)\s*[:=]\s*([^\s,;]+)")


def redact_text(text: str) -> str:
    return SECRET_RE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path escaped root")
    return resolved_candidate


def readme_quality_check(text: str) -> list[str]:
    required_phrases = [
        "defensive",
        "local fixtures",
        "authorization",
        "limitations",
        "tests",
    ]
    lowered = text.lower()
    return [phrase for phrase in required_phrases if phrase not in lowered]


class CapstoneQualityTests(unittest.TestCase):
    def test_redaction_removes_secret_value(self) -> None:
        redacted = redact_text("api_key=abc123")
        self.assertNotIn("abc123", redacted)
        self.assertIn("[REDACTED]", redacted)

    def test_path_boundary_rejects_escape(self) -> None:
        root = Path.cwd() / ".verification-temp" / "month12-quality-demo" / "reports"
        with self.assertRaises(ValueError):
            ensure_inside(root, root.parent / "outside")

    def test_readme_mentions_required_portfolio_context(self) -> None:
        readme = """
        Defensive evidence review using local fixtures.
        Authorization is required before use.
        Limitations and tests are documented for reviewers.
        """
        self.assertEqual([], readme_quality_check(readme))


if __name__ == "__main__":
    unittest.main()