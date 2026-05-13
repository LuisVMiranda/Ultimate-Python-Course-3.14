# Testing Packaged Desktop Behavior

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test desktop startup behavior without opening a window.
- Verify package metadata and launcher targets.
- Use fakes to check GUI-adjacent behavior.
- Explain what still needs manual testing after automated checks pass.

## 🧠 Layman Explanation

Testing a packaged desktop app is like checking a lamp before putting it in a customer's room. You can test the switch, cord, label, and basic power safely at the bench. You still need a final real-world placement check, but you do not wait until then to discover missing parts.

> Key mental model: automated packaging tests prove the app can start correctly; humans still review the actual window experience.

## 🌍 Why This Matters

Desktop apps have two testing layers:

1. Headless checks that run in automation: imports, metadata, app core, path rules, resource loading, and launcher functions.
2. Manual checks that require a real desktop: window appearance, focus order, OS integration, shortcuts, file dialogs, and installer behavior.

Professional teams use both. They do not ask CI to judge everything a human sees, and they do not ask humans to repeatedly check problems a test can catch.

| Behavior | Automated Check | Manual Check |
|---|---|---|
| Package imports | `import package` | Not needed every time |
| Metadata has GUI script | Parse `pyproject.toml` | Review launcher naming |
| Core command works | Unit test | Try real user workflow |
| Tkinter window opens | Keep behind fake or `--show` | Launch on target OS |
| Shortcut/installer behavior | Tool-specific smoke test | Real install test |

## 📚 Concept Walkthrough

The best tests for a package-ready desktop app avoid the display when possible. Instead of calling `tk.Tk()` in every test, test the function that decides what startup mode should run.

| Test Target | Good Assertion |
|---|---|
| Launcher parser | `--check` runs checks, `--show` opens GUI path |
| Metadata parser | GUI script target exists |
| Resource loader | Default template can be found |
| Path policy | Private paths are not shown |
| Core command | Returns user-facing status |

## 💻 Code Example

This example tests startup routing with a fake GUI launcher.

```python
from __future__ import annotations

from dataclasses import dataclass
import argparse
import unittest


@dataclass
class StartupProbe:
    gui_opened: bool = False
    checks_ran: bool = False


def run_headless_checks(probe: StartupProbe) -> int:
    probe.checks_ran = True
    return 0


def open_gui(probe: StartupProbe) -> int:
    probe.gui_opened = True
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Package startup router")
    parser.add_argument("--check", action="store_true", help="run headless smoke checks")
    parser.add_argument("--show", action="store_true", help="open the desktop UI")
    return parser


def route_startup(argv: list[str], probe: StartupProbe) -> int:
    args = build_parser().parse_args(argv)
    if args.show:
        return open_gui(probe)
    return run_headless_checks(probe)


class StartupRoutingTests(unittest.TestCase):
    def test_default_runs_headless_checks(self) -> None:
        probe = StartupProbe()
        exit_code = route_startup([], probe)

        self.assertEqual(exit_code, 0)
        self.assertTrue(probe.checks_ran)
        self.assertFalse(probe.gui_opened)

    def test_check_runs_headless_checks(self) -> None:
        probe = StartupProbe()
        route_startup(["--check"], probe)

        self.assertTrue(probe.checks_ran)
        self.assertFalse(probe.gui_opened)

    def test_show_routes_to_gui_path(self) -> None:
        probe = StartupProbe()
        route_startup(["--show"], probe)

        self.assertTrue(probe.gui_opened)
        self.assertFalse(probe.checks_ran)


def main() -> None:
    unittest.main(verbosity=2)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Opening a real Tkinter window during every package test.
- Testing only that files exist, not that the startup route works.
- Treating one successful launch on the developer machine as distribution proof.
- Ignoring Windows-specific GUI script behavior.
- Letting tests depend on private folders or installed packages outside the project.

## 💡 Reminder

A good package test can tell you whether the app is launchable without forcing a graphical session.

## 🧼 Clean-Code Lens

- Keep startup routing in a normal function.
- Make GUI-opening code injectable or easy to fake.
- Return exit codes for headless check commands.
- Keep manual GUI smoke-test steps written down.
- Avoid tests that require secrets, real user data, or a specific personal machine path.

## 🧪 Practice Tasks

1. Add a `--version` mode to the startup router and test the returned output through a fake writer.
2. Add a metadata test that verifies the GUI script target ends with `:main`.
3. Write a manual smoke-test checklist for the first real packaged launch.
4. Explain why a green headless test does not prove focus order or visual polish.

## ✅ Knowledge Check

1. Why should automated packaging tests avoid opening windows by default?
2. What does a fake GUI launcher let you prove?
3. Which desktop behaviors still need manual review?
4. Why should tests avoid private machine paths?
5. What is the purpose of an exit code in a headless check?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: --version flag
  INJECT: writer or return message
  ASSERT: version text
END

TASK 2
BEGIN
  PARSE: pyproject with tomllib
  FIND: project.gui-scripts
  ASSERT: value contains module:function
END

TASK 3
BEGIN
  INCLUDE: install, launch, close, keyboard, settings path, uninstall notes
END

TASK 4
BEGIN
  EXPLAIN: no display, no real widgets, no assistive tech, no OS shortcut check
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: automation-safe, startup route, layout/focus/installer, privacy, CI signal
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: tkinter](https://docs.python.org/3.14/library/tkinter.html)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- Package tests should prove startup routes and metadata without opening a GUI.
- Fakes let tests cover GUI-adjacent behavior safely.
- Manual desktop QA remains necessary for real window behavior.
- Good packaging tests are repeatable on another developer's machine.
