from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


PROJECT_CODE = """
def normalize_owner(owner: str) -> str:
    cleaned = owner.strip()
    if not cleaned:
        raise ValueError("owner is required")
    return cleaned.title()
"""


TEST_CODE = """
import unittest

from ticket_rules import normalize_owner


class TicketRuleTests(unittest.TestCase):
    def test_normalizes_owner_name(self):
        self.assertEqual(normalize_owner(" avery "), "Avery")

    def test_rejects_blank_owner(self):
        with self.assertRaises(ValueError):
            normalize_owner("   ")


if __name__ == "__main__":
    unittest.main()
"""


def build_demo_project(root: Path) -> None:
    (root / "ticket_rules.py").write_text(PROJECT_CODE, encoding="utf-8")
    (root / "test_ticket_rules.py").write_text(TEST_CODE, encoding="utf-8")


def run_discovery(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        project_root = Path(temporary)
        build_demo_project(project_root)
        result = run_discovery(project_root)
        print(result.stdout)
        print(result.stderr)
        if result.returncode != 0:
            raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
