# 06 - Testing, Debugging, and Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between testing expected behavior and debugging unexpected behavior.
- Identify which parts of a beginner project should be tested first.
- Write small `unittest` checks for validation, formatting, and file-loading helpers.
- Read a traceback calmly and use it to find the real problem.
- Keep menu input, data validation, storage, and display logic in separate responsibilities.
- Build the Month 01 task and notes tracker with safer input and file boundaries.
- Review a beginner capstone like a junior developer instead of only like a student.

## 🧠 Layman Explanation

Testing is how you ask, "Did this part of my program do what I promised it would do?"

Debugging is how you ask, "Why did my program do something different from what I expected?"

Imagine cooking a new recipe:

- Testing is tasting the soup before serving it.
- Debugging is figuring out why it tastes too salty, too cold, or burnt.

Professionals do both. They do not wait for a giant disaster. They check small behavior early, fix mistakes with evidence, and keep notes about what failed and why.

> Mental model: tests protect expected behavior; debugging explains unexpected behavior.

## 🌍 Why This Matters

In real work, code keeps changing:

- requirements change,
- file contents change,
- users type surprising input,
- old bugs try to come back.

Without tests, a change can silently break something that worked yesterday. Without debugging skills, a developer can waste hours changing random lines instead of proving the real cause.

This lesson matters because Month 01 ends with your first complete project. A complete project is not just "something that runs once on your machine." A complete project has:

- a small architecture,
- predictable input rules,
- safe file behavior,
- checks for core behavior,
- and a clear way to investigate failures.

That is the first professional standard you are building.

## 📚 Testing And Debugging Vocabulary

| Term | Meaning | Beginner Example | Professional Habit |
|---|---|---|---|
| Test | Code that checks expected behavior | `parse_task_number("2", 4)` should point to task index `1` | Check the contract before shipping a change. |
| Assertion | A statement a test verifies | `self.assertEqual(result, 1)` | Use the clearest assertion for the behavior. |
| Traceback | Python's error path | line number plus `ValueError` after bad input | Read the last line first, then trace upward. |
| Reproducer | The smallest input that still causes the bug | `"two"` or `"9"` for a task number | Shrink the problem before changing code. |
| Regression | A bug that comes back later | task formatting breaks after save/load changes | Add a test so the same bug stays fixed. |
| Boundary | Where outside data enters your program | terminal input, JSON files, file paths | Validate before trusting the data. |

## 💻 Test Small Helpers First

Testing becomes easier when the important decisions live in small functions.

```python
def format_task(title: str, priority: str, done: bool) -> str:
    marker = "x" if done else " "
    return f"[{marker}] {priority}: {title}"


def parse_task_number(raw_value: str, task_count: int) -> int:
    cleaned = raw_value.strip()
    if not cleaned:
        raise ValueError("Enter a task number.")
    if not cleaned.isdigit():
        raise ValueError("Task number must contain digits only.")

    number = int(cleaned)
    if not 1 <= number <= task_count:
        raise ValueError(f"Choose a task number between 1 and {task_count}.")

    return number - 1
```

These helpers are easier to test than a full menu loop because they:

- do not call `input()`,
- do not print to the terminal,
- do not read or write files,
- and return one clear result.

> Pure-function rule for Month 01: if a function calls `input()`, `print()`, `Path.read_text()`, or `Path.write_text()`, it is usually not the first place to start testing.

### What To Test First

| Helper Type | Good First Test | Why |
|---|---|---|
| Validation helper | reject blank titles or unknown priorities | catches boundary bugs early |
| Formatting helper | display `[x]` or `[ ]` correctly | keeps UI logic simple |
| Number parser | reject blank, text, or out-of-range values | prevents common menu crashes |
| Load helper | missing file returns safe default | makes first run predictable |
| Save helper | JSON structure stays consistent | protects stored data |

## 🧪 Beginner-Friendly `unittest` Examples

Python's built-in `unittest` module is enough for strong beginner testing. In Python 3.14, `TestCase` also gained more specialized assertions such as `assertStartsWith()`, `assertEndsWith()`, and `assertHasAttr()`. You do not need every new assertion on day one, but it is useful to know they exist.

```python
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


VALID_PRIORITIES = {"low", "normal", "high"}


def is_valid_priority(priority: str) -> bool:
    return priority in VALID_PRIORITIES


def parse_task_number(raw_value: str, task_count: int) -> int:
    cleaned = raw_value.strip()
    if not cleaned:
        raise ValueError("Enter a task number.")
    if not cleaned.isdigit():
        raise ValueError("Task number must contain digits only.")

    number = int(cleaned)
    if not 1 <= number <= task_count:
        raise ValueError(f"Choose a task number between 1 and {task_count}.")

    return number - 1


def load_tracker_data(path: Path) -> dict[str, object]:
    if not path.exists():
        return {"tasks": [], "notes": []}

    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("Tracker data must be a JSON object.")

    return data


class TrackerHelperTests(unittest.TestCase):
    def test_priority_validation_accepts_known_values(self) -> None:
        self.assertTrue(is_valid_priority("low"))
        self.assertTrue(is_valid_priority("normal"))
        self.assertFalse(is_valid_priority("urgent"))

    def test_out_of_range_task_number_is_rejected(self) -> None:
        with self.assertRaises(ValueError) as error:
            parse_task_number("9", 3)

        self.assertStartsWith(str(error.exception), "Choose a task number")

    def test_missing_tracker_file_returns_safe_default(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "tracker.json"
            data = load_tracker_data(path)

        self.assertEqual(data, {"tasks": [], "notes": []})
        self.assertEndsWith(path.name, ".json")


if __name__ == "__main__":
    unittest.main()
```

This example is still beginner-level, but it already teaches important habits:

- validate text before converting it,
- keep default data predictable,
- use specific assertions,
- and make error messages testable.

## 🧭 Debugging Flow With Real Evidence

Debugging is not guessing. It is a sequence of evidence.

### A Common Beginner Bug

Suppose your menu asks for a task number:

```python
raw_value = input("Task number: ")
task_index = int(raw_value) - 1
```

If the learner types `two`, Python will fail:

```text
Traceback (most recent call last):
  File "tracker.py", line 42, in <module>
    task_index = int(raw_value) - 1
ValueError: invalid literal for int() with base 10: 'two'
```

### How To Read It

| Evidence | Meaning | Next Question |
|---|---|---|
| `ValueError` | the value exists, but it has the wrong form | what exact text did the program receive? |
| `int(raw_value)` | conversion failed before any range check | should conversion happen later? |
| `'two'` | the raw input was not digits | where should validation happen? |
| `tracker.py`, line 42 | the failure happened at the menu boundary | can this logic move into a helper? |

### Better Investigation

Instead of changing random code, shrink the problem:

1. Reproduce with the smallest bad input: `"two"`.
2. Inspect the raw value before conversion.
3. Move parsing into `parse_task_number()`.
4. Add a test that proves `"two"` is rejected.
5. Run the program again with valid and invalid choices.

### Better Fix

```python
def parse_task_number(raw_value: str, task_count: int) -> int:
    cleaned = raw_value.strip()
    if not cleaned:
        raise ValueError("Enter a task number.")
    if not cleaned.isdigit():
        raise ValueError("Task number must contain digits only.")

    number = int(cleaned)
    if not 1 <= number <= task_count:
        raise ValueError(f"Choose a task number between 1 and {task_count}.")

    return number - 1
```

Now the conversion rule is explicit, reusable, and testable.

### When Prints Stop Helping

A short `print()` or `repr()` check is fine for Month 01. When that is not enough, Python's `breakpoint()` lets you pause execution and inspect values before the crash continues.

```python
def mark_done(raw_value: str, task_count: int) -> int:
    breakpoint()
    return parse_task_number(raw_value, task_count)
```

For Month 01, treat `breakpoint()` as a magnifying glass, not as a complicated workflow. Pause, inspect one or two variables, then continue. Save the more advanced debugger features for later months.

## 🧱 Capstone: Personal Task And Notes Tracker

Build a small command-line program that helps a learner track tasks and short notes.

### Required Features

| Feature | Requirement |
|---|---|
| Add task | Store non-empty title, priority, and done status |
| List tasks | Show numbered tasks with `[ ]` or `[x]` |
| Mark done | Accept a valid task number and mark it complete |
| Add note | Store a short text note |
| Save data | Write tasks and notes to JSON in a local project folder |
| Load data | Start with previous JSON data when available |
| Validate input | Reject empty titles, bad priorities, blank choices, and out-of-range task numbers |
| Test behavior | Test at least three pure or near-pure helpers |

### Suggested File Layout

```text
task_notes_tracker/
  tracker.py
  test_tracker.py
  data/
    tracker.json
```

### Capstone Architecture Contract

The project should not be one giant block of menu code.

| Responsibility | Good Function | Avoid |
|---|---|---|
| Validate task title | `create_task(title, priority)` | trimming and checking inside five different menu branches |
| Format output | `format_task(task, number)` | printing raw dictionary values everywhere |
| Parse menu choice | `parse_task_number(raw_value, task_count)` | calling `int(input(...))` directly |
| Save data | `save_tracker_data(state, path)` | writing JSON in the middle of the menu loop |
| Load data | `load_tracker_data(path)` | trusting any file contents without checks |
| User interaction | `show_menu()` or `main()` | mixing validation, formatting, file I/O, and state mutation in one block |

### Sample JSON Shape

Keep the saved data simple and predictable:

```json
{
  "tasks": [
    {
      "title": "Practice unittest basics",
      "priority": "high",
      "done": false
    }
  ],
  "notes": [
    "Use fictional practice data only."
  ]
}
```

This is a good Month 01 shape because:

- keys are named clearly,
- values are JSON-friendly,
- tasks and notes stay separate,
- and the file is easy to inspect by hand.

### Input And Error Contract

Every boundary should have a rule.

| Input Or State | Accept | Reject | User-Facing Response |
|---|---|---|---|
| Task title | non-empty text | blank or whitespace-only text | "Title cannot be empty." |
| Priority | `low`, `normal`, `high` | anything else | "Choose low, normal, or high." |
| Task number | digits inside the valid range | blank, text, zero, too large | "Choose a task number between 1 and N." |
| Tracker file | missing file on first run | broken JSON or wrong top-level shape | safe default for missing file, warning for broken file |
| Notes | short fictional text | private credentials or real personal data | keep practice data local and fictional |

### Fixed Safety Boundary For Month 01

Keep the tracker file in a known location such as `data/tracker.json`.

Do not let learners type arbitrary file paths for save and load yet. That would create extra risk and complexity before they fully understand validation, paths, and storage boundaries.

Also remember:

- menu input is outside input,
- JSON file contents are outside input,
- and both must be validated before the rest of the program trusts them.

## 🎓 Degree-Level Extension: Test Strategy For A Beginner Project

A professional project does not test everything in the same way. It chooses the cheapest reliable evidence for each behavior.

| Behavior | Best First Evidence | Why |
|---|---|---|
| Title and priority validation | pure function tests | fast, deterministic, cheap to rerun |
| Task formatting | pure function tests | no terminal or file needed |
| Missing file on first run | temporary-folder test | proves safe default behavior |
| Broken JSON | temporary test file with malformed text | proves failure path, not only happy path |
| Menu loop | manual smoke test | interactive code is harder to automate early |
| Full capstone | short README plus checklist | shows the project can be run by another person |

This is called test strategy: matching the type of proof to the type of behavior.

### Failure Investigation Record

When something fails, keep a short evidence note:

```text
BUG NOTE
Expected behavior:
Actual behavior:
Smallest input that reproduces it:
Function or file involved:
Likely cause:
Test to add after the fix:
```

This habit trains professional debugging. It also prevents "I fixed it somehow" from becoming the end of the story.

### Capstone Review Questions

Before calling the project complete, ask:

- Can someone run it from a fresh folder with clear instructions?
- Does it behave safely on first run, on missing file, and on damaged file?
- Does it reject empty titles and invalid menu choices?
- Are tasks and notes stored in a predictable JSON shape?
- Are pure functions tested before the full menu is tested?
- Does the README explain setup, usage, and known limitations?
- Would a reviewer see clear separation between data logic, storage logic, and terminal logic?

## 🧼 Clean-Code Lens

- Test behavior, not random implementation details.
- Keep parsing, formatting, storage, and menu logic in different functions.
- Validate raw text before converting it to numbers.
- Keep the save/load path fixed and local for Month 01.
- Use small, readable error messages.
- Let unexpected bugs stay visible during development.
- Add the regression test after fixing the bug, not weeks later.
- Use fictional practice data, not private notes, passwords, tokens, or customer data.

## ⚠️ Common Mistakes

- Testing the full menu first instead of testing the small helpers.
- Calling `int(input(...))` directly and crashing on text input.
- Printing inside helpers that should return values.
- Assuming the JSON file always exists and always has the right shape.
- Catching every error with bare `except` or `except Exception:`.
- Swallowing the traceback too early and losing the real clue.
- Saving unpredictable data shapes that are hard to load later.
- Debugging with real private notes, secrets, or personal data.
- Treating "the program ran once" as proof that the design is solid.

## 💡 Reminder

The first goal of testing is confidence in the important behavior. The first goal of debugging is evidence, not guessing.

## 🧪 Practice Tasks

1. Write tests for `is_valid_priority()` using valid and invalid values.
2. Write tests for `format_task()` with open and completed tasks.
3. Write `parse_task_number()` so it rejects blank text, non-digits, and out-of-range numbers.
4. Add `load_tracker_data(path)` so a missing file returns a safe default structure.
5. Create one malformed JSON example and decide what warning the user should see.
6. Build the menu with add, list, mark done, add note, save, and quit.
7. Write the failing test for one bug before you fix the code.
8. Run a fresh-folder smoke test and record what happened on first run.
9. Write a short `README.md` that explains setup, usage, limits, and test commands.

## ✅ Knowledge Check

1. Why is a pure function usually easier to test than a menu loop?
2. What is the difference between a test failure and a traceback from a crash?
3. Why should loaded JSON data be treated like outside input?
4. Why is it safer in Month 01 to keep the tracker file in a fixed local path?
5. What should you add after fixing a bug so the same problem is less likely to return?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: allowed values, unknown values, exact string matching
END

TASK 2
BEGIN
  CONSIDER: done marker, open marker, priority text, title placement
END

TASK 3
BEGIN
  CONSIDER: strip, digits check, int conversion, range validation, returned index
END

TASK 4
BEGIN
  CONSIDER: Path.exists, default tasks list, default notes list, UTF-8
END

TASK 5
BEGIN
  CONSIDER: JSONDecodeError, friendly warning, safe default or stop decision
END

TASK 6
BEGIN
  CONSIDER: while loop, small action functions, validation before mutation
END

TASK 7
BEGIN
  CONSIDER: bug reproducer, expected behavior, failing assertion first
END

TASK 8
BEGIN
  CONSIDER: empty data folder, first run behavior, save then reload
END

TASK 9
BEGIN
  CONSIDER: run command, test command, features, limitations, fictional data note
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: no side effects, expected vs unexpected behavior, untrusted file data, local safety boundary, regression test
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 `pdb` documentation](https://docs.python.org/3.14/library/pdb.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [What is New in Python 3.14: `unittest`](https://docs.python.org/3.14/whatsnew/3.14.html#unittest)

## 🧭 Takeaways

- Tests and debugging solve different problems and both matter.
- Small helpers are the best first targets for beginner tests.
- Tracebacks are evidence, not proof that you are bad at programming.
- Menu input and JSON files are both outside input that must be validated.
- A useful beginner capstone can still show professional boundaries.
- A bug is not fully fixed until the reasoning is clear and the behavior is checked again.
