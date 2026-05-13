from __future__ import annotations

import re
import unittest
from pathlib import Path


USERNAME_RE = re.compile(r"^[a-z][a-z0-9_-]{2,31}$")


def normalize_username(raw_value: str) -> str:
    candidate = raw_value.strip().lower()
    if not USERNAME_RE.fullmatch(candidate):
        raise ValueError("username must use safe account-name characters")
    return candidate


def ensure_child_path(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path is outside the approved lab root")
    return resolved_candidate


class SecurityBehaviorTests(unittest.TestCase):
    def test_username_accepts_expected_account_name(self) -> None:
        self.assertEqual("analyst_01", normalize_username(" Analyst_01 "))

    def test_username_rejects_script_like_text(self) -> None:
        with self.assertRaisesRegex(ValueError, "safe account-name"):
            normalize_username("<script>alert(1)</script>")

    def test_path_boundary_rejects_parent_escape(self) -> None:
        root = Path.cwd() / ".verification-temp" / "month11-risk-tests" / "approved"
        root.mkdir(parents=True, exist_ok=True)
        outside = root.parent / "outside.txt"
        with self.assertRaisesRegex(ValueError, "outside"):
            ensure_child_path(root, outside)


if __name__ == "__main__":
    unittest.main()