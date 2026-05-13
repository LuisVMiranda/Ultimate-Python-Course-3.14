from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
import platform
import unittest


@dataclass(frozen=True)
class PathFacts:
    platform_system: str
    current_working_directory: str
    home_directory_available: bool
    requested_root: str
    approved_root: str
    inside_approved_root: bool


def is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def collect_path_facts(requested_root: Path, approved_root: Path) -> PathFacts:
    try:
        home_available = Path.home().exists()
    except RuntimeError:
        home_available = False

    return PathFacts(
        platform_system=platform.system() or "Unknown",
        current_working_directory=str(Path.cwd()),
        home_directory_available=home_available,
        requested_root=str(requested_root),
        approved_root=str(approved_root),
        inside_approved_root=is_inside(requested_root, approved_root),
    )


class PathFactTests(unittest.TestCase):
    def test_inside_scope_is_detected(self) -> None:
        approved = Path("server-audit-lab").resolve()
        requested = approved / "app"
        facts = collect_path_facts(requested, approved)
        self.assertTrue(facts.inside_approved_root)

    def test_outside_scope_is_detected(self) -> None:
        approved = Path("server-audit-lab").resolve()
        requested = approved.parent / "other-project"
        facts = collect_path_facts(requested, approved)
        self.assertFalse(facts.inside_approved_root)

    def test_facts_can_be_serialized(self) -> None:
        facts = collect_path_facts(Path("server-audit-lab"), Path("."))
        payload = json.dumps(asdict(facts), sort_keys=True)
        self.assertIn("current_working_directory", payload)


if __name__ == "__main__":
    unittest.main()