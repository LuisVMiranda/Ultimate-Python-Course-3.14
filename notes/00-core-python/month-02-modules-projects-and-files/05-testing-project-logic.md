# 05 - Testing Project Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why project logic should be tested before file-moving side effects.
- Write `unittest` tests for categorization, destination naming, plan generation, and safe apply behavior.
- Use temporary directories without depending on personal folders.
- Keep tests independent, readable, and focused on behavior.
- Recognize brittle tests, privacy leaks, race-condition assumptions, and weak coverage claims.
- Build a small review checklist for the Month 02 file organizer capstone.

## 🧠 Layman Explanation

Testing project logic is like checking a moving plan before anyone lifts a box. You can inspect the label on each box, the room it belongs in, and whether two boxes have the same name before anything is moved.

For the file organizer, the safest first tests do not move files. They test decisions: which category a file belongs to, which destination path would be used, whether duplicates get renamed, and whether folders are skipped.

> Mental model: test decisions before side effects, then test side effects inside a controlled sandbox.

## 🌍 Why This Matters

Professional tools need trust. If a script moves user files, the user should not rely on hope, memory, or "it worked on my machine." Tests create repeatable evidence that the program behaves correctly before it touches real data.

Testing also improves design. A function that is hard to test often mixes too many responsibilities. For example, if one function parses command-line arguments, scans a folder, prints output, moves files, and handles errors, you cannot easily prove one part is correct. Splitting the code into small functions makes the program easier to test, debug, and maintain.

In real jobs, this habit appears in automation tools, data importers, web backends, security utilities, finance scripts, and deployment helpers. The details change, but the same rule keeps showing up: isolate decisions from irreversible actions.

## 📚 Test Target Map

The file organizer capstone has several layers. Test the lower, calmer layers first.

| Behavior | Good Test Target | Why It Comes First |
|---|---|---|
| Extension category | `category_for(path)` | Pure, fast, no filesystem required |
| Destination naming | `unique_destination(path)` | Prevents overwrite bugs |
| Folder scanning | `build_plan(source, output)` | Proves the dry-run plan before moving |
| CLI arguments | `parse_args(argv)` or `run(argv)` | Tests command behavior without a real terminal |
| Actual moving | `apply_plan(plan)` | Side effects need a temporary sandbox |
| Printed output | Small summary tests | Useful later, but formatting is less important than behavior |

Notice the order. You are not avoiding integration tests forever. You are earning the right to write them by proving the planner first.

## 🧱 A Testable Planner Shape

Before writing tests, imagine a planner module with small responsibilities:

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str


CATEGORIES = {
    ".pdf": "documents",
    ".docx": "documents",
    ".jpg": "images",
    ".jpeg": "images",
    ".png": "images",
    ".csv": "data",
    ".txt": "text",
}


def category_for(path: Path) -> str:
    return CATEGORIES.get(path.suffix.lower(), "other")


def unique_destination(destination: Path) -> Path:
    if not destination.exists():
        return destination

    counter = 1
    while True:
        candidate = destination.with_name(
            f"{destination.stem}-{counter}{destination.suffix}"
        )
        if not candidate.exists():
            return candidate
        counter += 1
```

This code is not the whole capstone. It is the part that makes testing easy. The functions accept values, return values, and avoid hidden global decisions.

## 💻 Testing A Pure Function

A pure function is a function whose result depends only on its input and does not change the outside world. `category_for()` is pure because it only looks at the path suffix.

```python
import unittest
from pathlib import Path

from organizer.planner import category_for


class CategoryForTests(unittest.TestCase):
    def test_pdf_is_document(self) -> None:
        self.assertEqual(category_for(Path("invoice.pdf")), "documents")

    def test_extension_is_case_insensitive(self) -> None:
        self.assertEqual(category_for(Path("PHOTO.JPG")), "images")

    def test_unknown_extension_is_other(self) -> None:
        self.assertEqual(category_for(Path("archive.unknown")), "other")

    def test_file_without_extension_is_other(self) -> None:
        self.assertEqual(category_for(Path("README")), "other")


if __name__ == "__main__":
    unittest.main()
```

These tests do not create files. `Path("invoice.pdf")` is just a path value here. The file does not need to exist.

### Why These Tests Are Strong

| Test | Professional Habit |
|---|---|
| Known suffix | Proves the happy path |
| Uppercase suffix | Catches real-world filename variation |
| Unknown suffix | Proves the fallback |
| No suffix | Covers an edge case without guessing |

The goal is not to test every possible filename. The goal is to test the rules that matter.

## 🧪 Testing With A Temporary Directory

When a test needs real files, avoid your actual Downloads, Desktop, or project folder. Use `tempfile.TemporaryDirectory()` so each test gets a disposable workspace.

```python
import tempfile
import unittest
from pathlib import Path

from organizer.planner import unique_destination


class UniqueDestinationTests(unittest.TestCase):
    def test_returns_original_when_available(self) -> None:
        with tempfile.TemporaryDirectory() as folder_name:
            folder = Path(folder_name)
            destination = folder / "invoice.pdf"

            self.assertEqual(unique_destination(destination), destination)

    def test_adds_counter_when_file_exists(self) -> None:
        with tempfile.TemporaryDirectory() as folder_name:
            folder = Path(folder_name)
            destination = folder / "invoice.pdf"
            destination.write_text("existing", encoding="utf-8")

            self.assertEqual(unique_destination(destination), folder / "invoice-1.pdf")

    def test_skips_used_counter_names(self) -> None:
        with tempfile.TemporaryDirectory() as folder_name:
            folder = Path(folder_name)
            destination = folder / "invoice.pdf"
            destination.write_text("existing", encoding="utf-8")
            (folder / "invoice-1.pdf").write_text("existing", encoding="utf-8")

            self.assertEqual(unique_destination(destination), folder / "invoice-2.pdf")


if __name__ == "__main__":
    unittest.main()
```

`TemporaryDirectory()` creates a folder and removes it when the `with` block finishes. Python's documentation describes it as a context-manager-friendly tool for temporary directories with automatic cleanup.

## 🧭 Testing Plan Generation

The next layer checks whether a source folder becomes the right list of planned moves. This still should not move files.

```python
from pathlib import Path


def build_plan(source_folder: Path, output_folder: Path) -> list[PlannedMove]:
    moves: list[PlannedMove] = []

    for path in sorted(source_folder.iterdir()):
        if not path.is_file():
            continue
        category = category_for(path)
        destination = unique_destination(output_folder / category / path.name)
        moves.append(PlannedMove(path, destination, category))

    return moves
```

The `sorted()` call makes the plan order predictable. Predictable ordering makes test failures easier to read.

```python
import tempfile
import unittest
from pathlib import Path

from organizer.planner import build_plan


class BuildPlanTests(unittest.TestCase):
    def test_builds_plan_for_regular_files(self) -> None:
        with tempfile.TemporaryDirectory() as folder_name:
            workspace = Path(folder_name)
            source = workspace / "source"
            output = workspace / "organized"
            source.mkdir()

            (source / "invoice.pdf").write_text("sample", encoding="utf-8")
            (source / "photo.jpg").write_text("sample", encoding="utf-8")

            plan = build_plan(source, output)

            self.assertEqual(len(plan), 2)
            self.assertEqual(plan[0].category, "documents")
            self.assertEqual(plan[0].destination, output / "documents" / "invoice.pdf")
            self.assertEqual(plan[1].category, "images")

    def test_skips_folders(self) -> None:
        with tempfile.TemporaryDirectory() as folder_name:
            workspace = Path(folder_name)
            source = workspace / "source"
            output = workspace / "organized"
            source.mkdir()

            (source / "nested").mkdir()
            (source / "notes.txt").write_text("sample", encoding="utf-8")

            plan = build_plan(source, output)

            self.assertEqual(len(plan), 1)
            self.assertEqual(plan[0].source.name, "notes.txt")


if __name__ == "__main__":
    unittest.main()
```

These tests prove the dry-run plan. They do not call `Path.move()`, `Path.rename()`, or `shutil.move()`.

## 🔐 Safety, Privacy, And Race-Condition Limits

Filesystem tests can accidentally teach unsafe habits if they are too casual. Keep these boundaries explicit.

| Risk | What Can Go Wrong | Safer Habit |
|---|---|---|
| Real user folders | Test deletes or moves personal files | Use temporary directories |
| Private paths in logs | Shared test output reveals usernames or client folders | Assert relative names or sanitized summaries |
| Blind overwrite | Existing files are replaced | Test conflict naming before apply behavior |
| Symlink surprises | A path may point somewhere unexpected | Decide and test whether symlinks are skipped or followed |
| Race assumptions | A path can change between planning and moving | Re-check important conditions during apply |
| Broad exception catching | Real defects get hidden | Assert specific expected failures |

`unique_destination()` is useful, but it is not a magic lock. Another process could create the same destination after your test checks it and before your program moves the file. For a beginner capstone, the right lesson is awareness: plan carefully, avoid blind overwrites, and keep the final moving function small enough to review.

> Professional testing does not pretend risk disappeared. It states what is proven, what is controlled, and what still needs caution.

## 💻 Testing Apply Behavior In A Sandbox

Only after the planner is tested should you test the function that changes files. Keep the apply function small:

```python
def apply_plan(plan: list[PlannedMove]) -> None:
    for move in plan:
        move.destination.parent.mkdir(parents=True, exist_ok=True)
        move.source.move(move.destination)
```

In Python 3.14, `Path.move()` can move a file or directory tree and returns the new `Path`. The capstone still needs `unique_destination()` and tests because `Path.move()` can overwrite when both paths are existing files.

Now test the behavior inside a temporary directory:

```python
import tempfile
import unittest
from pathlib import Path

from organizer.planner import PlannedMove, apply_plan


class ApplyPlanTests(unittest.TestCase):
    def test_apply_plan_moves_file_into_category_folder(self) -> None:
        with tempfile.TemporaryDirectory() as folder_name:
            workspace = Path(folder_name)
            source = workspace / "source" / "invoice.pdf"
            destination = workspace / "organized" / "documents" / "invoice.pdf"
            source.parent.mkdir()
            source.write_text("sample", encoding="utf-8")

            apply_plan([PlannedMove(source, destination, "documents")])

            self.assertFalse(source.exists())
            self.assertEqual(destination.read_text(encoding="utf-8"), "sample")


if __name__ == "__main__":
    unittest.main()
```

This is an integration-style test because it checks real filesystem behavior. It is still safe because it runs inside a temporary folder.

## 🧰 Testing CLI Boundaries Without A Real Terminal

The CLI should be thin. It should parse arguments, call planner functions, print output, and choose an exit code. A testable CLI often exposes a `run(argv)` function.

```python
import argparse
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="file-organizer",
        description="Preview or apply a safe file organization plan.",
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("organized"))
    parser.add_argument("--apply", action="store_true")
    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.source.exists() or not args.source.is_dir():
        parser.error("source must be an existing folder")

    plan = build_plan(args.source, args.output)
    print(f"Planned moves: {len(plan)}")

    if args.apply:
        apply_plan(plan)
        print("Applied plan.")
    else:
        print("Preview only. Pass --apply to move files.")

    return 0
```

The important testing idea is the function boundary. A test can call `run([str(source)])` directly instead of pretending to type into a terminal.

For this month, keep CLI tests small. Do not test every printed character. Test the command outcome and the file behavior that matters.

## ⚠️ Brittle Test Smells

| Smell | Why It Is Brittle | Better Habit |
|---|---|---|
| Uses your real desktop path | Fails on another computer and risks real files | Use a temporary directory |
| Depends on test order | One test changes another | Each test creates its own setup |
| Tests printed text only | Formatting changes break behavior tests | Test returned data and state first |
| Moves real files | Risky and slow | Test plans first; apply only in sandbox |
| Catches all errors | Hides real failures | Assert specific exceptions or let tests fail |
| Uses current working directory accidentally | Passes only from one folder | Use explicit paths |
| Chases coverage percentage only | High coverage can still miss important cases | Review behavior, edge cases, and risk |

## 🧪 Debugging A Failing Test

When a test fails, slow down. The failure is information.

| Failure Clue | Likely Cause | Investigation Step |
|---|---|---|
| Expected `images`, got `other` | Suffix mapping is missing or case-sensitive | Print or inspect `path.suffix.lower()` |
| Expected `invoice-2.pdf`, got `invoice-1.pdf` | Conflict loop did not check existing numbered names | Create both existing files in the test |
| Plan length is too large | Folders or unsupported paths were included | Check `path.is_file()` policy |
| Test passes alone but fails with all tests | Shared state or shared folder | Give each test its own fixture |
| Test fails only on another machine | Hard-coded path or platform assumption | Replace personal paths with temporary paths |

A professional debugging note should record the failing behavior, the smallest reproduction, the suspected layer, and the fix. That record becomes useful when a similar bug appears later.

## 🧑‍⚖️ Degree-Level Design Review

Use these questions to evaluate whether your tests prove meaningful behavior rather than only checking that code ran once.

| Review Question | Strong Answer |
|---|---|
| What is the unit under test? | A named function with clear inputs and outputs |
| What external state does the test need? | Only a temporary directory or none at all |
| What risk does the test reduce? | Wrong category, overwrite, skipped file, accidental apply |
| What does the test intentionally not prove? | Full OS behavior, every race condition, every filesystem edge case |
| Can the test fail for a useful reason? | Yes, the assertion points to a specific behavior |

This is the difference between "I wrote tests" and "I know what confidence my tests provide."

## 💡 Reminder

The first tests for a file-changing tool should prove that the tool knows what it plans to do. The side-effect tests come after that, inside a controlled folder.

## 🧼 Clean-Code Lens

- Test pure functions before integration behavior.
- Use temporary directories for file tests.
- Avoid relying on real user folders, absolute personal paths, or the current working directory.
- Keep tests short and named after behavior.
- Test edge cases: unknown extensions, uppercase extensions, duplicate names, empty folders, and nested folders.
- Test dry-run behavior before `--apply` behavior.
- Let unexpected exceptions fail tests instead of hiding them.
- Keep test data harmless, fictional, and small.
- Treat filesystem apply code as reliability-sensitive.

## ⚠️ Common Mistakes

- Writing only happy-path tests and missing empty folders, uppercase suffixes, duplicate names, and files without suffixes.
- Testing the printed dry-run table while ignoring the planned move data.
- Sharing one temporary folder across tests and creating order-dependent failures.
- Catching exceptions inside tests without asserting the expected failure.
- Using real local folders because they are convenient.
- Forgetting to test preview mode before testing actual moves.
- Treating coverage percentage as proof that important behavior was tested.
- Assuming `Path.move()` removes the need for conflict checks.
- Ignoring path privacy in test output and screenshots.

## 🧪 Practice Tasks

1. Write four tests for `category_for()`: known document, uppercase image, unknown suffix, and no suffix.
2. Write three tests for `unique_destination()`: available path, one existing conflict, and multiple existing conflicts.
3. Write a test that creates two temporary files and verifies `build_plan()` returns two planned moves in a predictable order.
4. Write a test that verifies `build_plan()` skips folders.
5. Write one sandboxed test for `apply_plan()` that proves a file moved into a category folder.
6. Add a short project `README.md` section explaining how to run `python -m unittest` from the project root.
7. Write a short test-review note explaining which behavior is not fully proven by your current tests.

## 🧑‍🏫 Seminar Prompts

Discuss these prompts with a peer, mentor, or in your own engineering journal:

1. Why is a dry-run plan easier to test than a command that immediately moves files?
2. When is it acceptable to test printed output directly, and when is it better to test returned data?
3. What race condition can still exist between `unique_destination()` and `Path.move()`?
4. Why might high coverage still fail to protect a filesystem tool?
5. What test would make you trust the Month 02 capstone enough to run it on copied sample files?

## ✅ Knowledge Check

1. Why should planning logic be tested before actual file moving?
2. What problem does `TemporaryDirectory()` solve?
3. Why is a test that uses your real Downloads folder weak?
4. What is the difference between testing returned data and testing printed text?
5. Why should each test create its own setup?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: known extension, uppercase extension, unknown fallback, no suffix
END

TASK 2
BEGIN
  CONSIDER: available path, existing path, numbered suffix loop
END

TASK 3
BEGIN
  CONSIDER: temp folder, write_text, build_plan, sorted order, destinations
END

TASK 4
BEGIN
  CONSIDER: nested directory, is_file policy, one planned regular file
END

TASK 5
BEGIN
  CONSIDER: sandbox source, destination parent, apply_plan, source gone, destination text
END

TASK 6
BEGIN
  CONSIDER: project root, python -m unittest, expected passing output
END

TASK 7
BEGIN
  CONSIDER: race limits, platform differences, formatting not central, no real personal files
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: decisions before side effects, isolated filesystem, portability, behavior vs formatting, independence
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 Tutorial: Modules](https://docs.python.org/3.14/tutorial/modules.html)

## 🧭 Takeaways

- Test decisions before side effects.
- Temporary directories make filesystem tests safer and more portable.
- Pure functions are easier to test than command-line flows.
- Good tests do not depend on your personal folders.
- `Path.move()` is useful in Python 3.14, but tests still need conflict and safety checks.
- If code is hard to test, simplify its responsibilities.
