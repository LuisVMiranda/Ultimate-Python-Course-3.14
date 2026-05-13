# Tests, Release Checks, And Portfolio README

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test deterministic game rules without a display.
- Write release checks that catch missing files and unsafe reports.
- Draft a portfolio README that explains the finished project.
- Connect testing, packaging, and storytelling into one capstone handoff.

## 🧠 Layman Explanation

Tests prove the game rules behave. Release checks prove the handoff is not missing pieces. The README proves a human reviewer can understand what you built. A capstone needs all three because code alone does not tell the whole story.

> Key mental model: portfolio evidence is code plus proof plus explanation.

## 🌍 Why This Matters

Hiring reviewers and teammates rarely have unlimited time. They need fast signals: what the project does, how to run it, what decisions matter, and whether the basics were checked. A strong README and smoke checks make the project easier to trust.

| Evidence | What it proves | Example |
|---|---|---|
| Unit tests | Rule correctness | Score changes once per star |
| Smoke checks | Launch and file readiness | Main module exists |
| Release report | Handoff discipline | No private absolute paths |
| README | Communication | Clear run command and project story |

## 📚 Concept Walkthrough

The capstone should include:

1. Tests for core rules.
2. A smoke check command that does not require long play.
3. A local report with relative artifact names.
4. A README outline that states scope, controls, architecture, tests, and next improvements.

The README should not exaggerate. It should describe the game that exists.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Testing only launch behavior and never testing rules.
- Writing a README that omits controls or run instructions.
- Listing features planned for the future as if they already exist.
- Including local usernames or absolute folder paths in reports.
- Depending on a graphical window for every test.

## 💡 Reminder

A reviewer should be able to understand your game, run it, and see your engineering habits without asking for private context.

## 🧼 Clean-Code Lens

- Keep rule tests separate from display smoke checks.
- Test privacy-sensitive reports as plain text.
- Use simple README sections that match the project.
- Prefer repeatable commands over manual-only proof.
- Keep generated report folders out of learner-written source.

## 🧪 Practice Tasks

1. Add a README section named `Known Limits`.
2. Write a test that rejects reports containing `C:\Users` or `/home/`.
3. Add a smoke-check result for `assets`.
4. Write three bullet points explaining the architecture to a hiring reviewer.

## ✅ Knowledge Check

1. Why should rule tests avoid requiring a game window?
2. What should a portfolio README explain first?
3. Why is report privacy part of release quality?
4. What is the difference between a smoke check and a full playtest?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: speed, determinism, CI, display availability
END

CHECK 2
BEGIN
  CONSIDER: what it is, how to run, controls, proof
END

CHECK 3
BEGIN
  CONSIDER: usernames, absolute paths, data minimization
END

CHECK 4
BEGIN
  CONSIDER: quick launch/file check versus human gameplay judgment
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- A capstone handoff needs proof, not just source files.
- README writing is part of engineering communication.
- Privacy checks belong in small local projects too.
