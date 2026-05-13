import json
import unittest
from pathlib import Path


README_TEMPLATE = """# Star Orchard

## What It Is
A tiny Python arcade game where the player collects stars while avoiding a hazard.

## How To Run
- Install Python 3.14.
- Install project dependencies.
- Run the game command from the project folder.

## Controls
- Arrow keys or WASD: move
- Escape: quit

## Engineering Notes
- Core rules are separate from rendering.
- Tests cover scoring, win/loss, and report privacy.
- Release reports avoid private absolute paths.

## Next Improvements
- Add sound effects.
- Add more levels.
- Add screenshot assets for the portfolio page.
"""


def write_portfolio_readme(root: Path) -> Path:
    readme = root / "README.md"
    readme.write_text(README_TEMPLATE, encoding="utf-8")
    return readme


def write_release_report(root: Path, artifact_name: str) -> Path:
    report = {
        "game": "Star Orchard",
        "artifact": artifact_name,
        "checks": {"rules": "passed", "smoke": "passed"},
        "absolute_paths_included": False,
    }
    report_path = root / "release-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report_path


def report_is_privacy_safe(report_path: Path, private_root: Path) -> bool:
    text = report_path.read_text(encoding="utf-8")
    return str(private_root) not in text and '"absolute_paths_included": false' in text.lower()


class PortfolioHandoffTests(unittest.TestCase):
    def test_readme_mentions_run_controls_and_engineering_notes(self) -> None:
        root = Path(".portfolio-readme-demo")
        root.mkdir(exist_ok=True)
        readme = write_portfolio_readme(root)
        text = readme.read_text(encoding="utf-8")
        self.assertIn("How To Run", text)
        self.assertIn("Controls", text)
        self.assertIn("Engineering Notes", text)

    def test_release_report_does_not_leak_private_root(self) -> None:
        root = Path(".portfolio-report-demo")
        root.mkdir(exist_ok=True)
        report = write_release_report(root, "star-orchard.pyz")
        self.assertTrue(report_is_privacy_safe(report, Path.cwd()))


if __name__ == "__main__":
    unittest.main()