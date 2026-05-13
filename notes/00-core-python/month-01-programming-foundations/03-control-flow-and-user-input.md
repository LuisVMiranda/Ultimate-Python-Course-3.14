# 03 - Control Flow and User Input

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `if`, `elif`, and `else` to make decisions.
- Use `for` and `while` loops for repeated work.
- Read simple terminal input with `input()`.
- Validate text before treating it as trusted data.
- Separate menu decisions from the code that prints and asks questions.
- Build an interactive menu flow that is safer to test and easier to extend.

## 🧠 Layman Explanation

Control flow is how a program chooses its path.

Imagine a vending machine:

- If the user chooses water, dispense water.
- If the user chooses coffee, dispense coffee.
- If the user chooses an invalid option, show an error.
- Repeat until the user is done.

That is control flow: decisions and repetition.

> Mental model: variables remember information; control flow decides what happens next.

In the previous lesson, values and variables gave your program memory. In this lesson, conditions and loops give your program judgment. A program that only runs from top to bottom is like a checklist. A program with control flow can react.

## 🌍 Why This Matters

Almost every useful program needs decisions:

- A login system checks whether a password is correct.
- A script skips files that are already processed.
- A game checks whether the player has lost.
- A finance tool warns when a balance is negative.
- A web API returns different status codes for different outcomes.
- A support tool keeps asking for a valid ticket number until the operator enters one.

Professional developers care about control flow because mistakes here often become confusing user experiences, bad data, or bugs that are hard to reproduce. An infinite loop can freeze a terminal. A missing validation check can store empty records. A branch that does too many jobs can hide errors for weeks.

## 📚 Decision Tools

| Tool | Use When | Example |
|---|---|---|
| `if` | One condition matters | If total is high, apply discount |
| `elif` | Several exclusive choices exist | Bronze, silver, or gold plan |
| `else` | Fallback path | Invalid option |
| `for` | Repeat over known items | For each task in tasks |
| `while` | Repeat until a condition changes | While menu is open |
| `break` | Leave a loop early | Stop when the user chooses quit |
| `continue` | Skip to the next loop cycle | Ask again after invalid input |

`for` loops usually mean "I have a known collection." `while` loops usually mean "keep going until a condition changes."

```python
tasks = ["Read docs", "Practice loops", "Review notes"]

for task in tasks:
    print(task)
```

```python
attempts_remaining = 3

while attempts_remaining > 0:
    print(f"Attempts left: {attempts_remaining}")
    attempts_remaining = attempts_remaining - 1
```

Both repeat work, but they answer different design questions. The `for` loop asks, "What should I do with each item?" The `while` loop asks, "Should I keep going?"

## 💻 A Small Menu Program

This first version keeps everything in one place so you can see the shape of the flow.

```python
tasks = []

while True:
    print("\nTask Menu")
    print("1. Add task")
    print("2. Show tasks")
    print("3. Quit")

    choice = input("Choose an option: ").strip()

    if choice == "1":
        task = input("Task name: ").strip()
        if task:
            tasks.append(task)
            print("Task added.")
        else:
            print("Task cannot be empty.")
    elif choice == "2":
        if not tasks:
            print("No tasks yet.")
        else:
            for index, task in enumerate(tasks, start=1):
                print(f"{index}. {task}")
    elif choice == "3":
        print("Goodbye!")
        break
    else:
        print("Please choose 1, 2, or 3.")
```

This is a reasonable beginner program. It has a loop, branches, validation for blank tasks, and a clear exit path.

## 🔍 Reading The Flow

The program has one main loop. Inside that loop, the user chooses a path. Some paths do a small action and return to the menu. The quit path uses `break` to leave the loop.

| Input | Path | Program State Afterward |
|---|---|---|
| `"1"` | Ask for a task and add it if not empty | Task list may grow |
| `"2"` | Show tasks or explain that none exist | Task list stays the same |
| `"3"` | Say goodbye and stop | Loop ends |
| Anything else | Show a validation message | Task list stays the same |

Notice that the program handles invalid menu choices without crashing. That is the first beginner version of reliability: the program expects imperfect input.

## 🧭 Input Is A Boundary

`input()` always gives your program text. If a user types `1`, your program receives `"1"`, not the number `1`.

That detail matters because this condition is false:

```python
choice = input("Choose an option: ")

if choice == 1:
    print("This will not run when the user types 1.")
```

This condition is the correct beginner version:

```python
choice = input("Choose an option: ").strip()

if choice == "1":
    print("Add task")
```

The `.strip()` call removes extra spaces around the answer. Without it, `"1 "` would not equal `"1"`.

> Professional habit: convert and validate external input near the place where it enters the program.

For terminal programs, `input()` is the boundary. For file-based programs, the file reader is the boundary. For web apps, the request is the boundary. Different tools, same habit.

## 🧪 Testable Decision Logic

The first menu works, but it mixes three jobs:

| Job | Example In The First Version | Why It Matters |
|---|---|---|
| Input/output | `input()` and `print()` | Hard to test automatically |
| Validation | `if task:` | Protects the program from bad data |
| Decision | `if choice == "1"` | Controls what action happens |

As programs grow, move small pieces of decision logic into functions. You do not need a complex architecture yet. You only need cleaner boundaries.

```python
def parse_menu_choice(raw_choice: str) -> str | None:
    choice = raw_choice.strip()
    if choice in {"1", "2", "3"}:
        return choice
    return None


print(parse_menu_choice(" 1 "))
print(parse_menu_choice("delete everything"))
```

This function receives uncertain text and returns a cleaner value. It returns `None` when the input is not allowed.

You can test this function without typing into the terminal:

```python
def parse_menu_choice(raw_choice: str) -> str | None:
    choice = raw_choice.strip()
    if choice in {"1", "2", "3"}:
        return choice
    return None


assert parse_menu_choice("1") == "1"
assert parse_menu_choice(" 2 ") == "2"
assert parse_menu_choice("9") is None
assert parse_menu_choice("") is None
```

`assert` is a simple way to state, "This should be true." Later, you will use stronger testing tools, but this is enough to learn the habit.

## 💻 A Cleaner Menu Version

This version is still beginner-friendly, but it separates a few responsibilities.

```python
def parse_menu_choice(raw_choice: str) -> str | None:
    choice = raw_choice.strip()
    if choice in {"1", "2", "3"}:
        return choice
    return None


def format_tasks(tasks: list[str]) -> str:
    if not tasks:
        return "No tasks yet."

    lines = []
    for index, task in enumerate(tasks, start=1):
        lines.append(f"{index}. {task}")
    return "\n".join(lines)


tasks: list[str] = []

while True:
    print("\nTask Menu")
    print("1. Add task")
    print("2. Show tasks")
    print("3. Quit")

    choice = parse_menu_choice(input("Choose an option: "))

    if choice == "1":
        task = input("Task name: ").strip()
        if task:
            tasks.append(task)
            print("Task added.")
        else:
            print("Task cannot be empty.")
    elif choice == "2":
        print(format_tasks(tasks))
    elif choice == "3":
        print("Goodbye!")
        break
    else:
        print("Please choose 1, 2, or 3.")
```

This version still uses `input()` and `print()` in the main loop, but parsing and formatting now live in small functions. That makes the program easier to extend in lesson 04.

## 🎓 Degree-Level Extension: Modeling State and Decisions

Control flow is easy when there are only three menu choices. It becomes harder when a program must remember state across many decisions. A serious learner should start noticing how decisions form a model of the program.

| Program State | Valid User Action | Invalid User Action | Safe Response |
|---|---|---|---|
| No tasks exist | Add task, quit | Mark task done | Explain that no tasks exist |
| Tasks exist | Add, list, mark done, quit | Choose task outside range | Reject and show valid range |
| Input is blank | Ask again | Store blank value | Do not save bad data |
| User asks to quit | Confirm or exit | Continue accidentally | Use a clear exit branch |
| User enters private data | Refuse or warn when inappropriate | Print it back into logs | Avoid exposing sensitive values |

This table is a simple state model. It helps you think like a software designer instead of only thinking line by line.

### Validation Boundary Example

Convert and validate user input at the edge of the program. Do not let uncertain text spread everywhere.

```python
def parse_task_number(raw_value: str, task_count: int) -> int | None:
    cleaned_value = raw_value.strip()
    if not cleaned_value.isdecimal():
        return None

    selected_number = int(cleaned_value)
    if 1 <= selected_number <= task_count:
        return selected_number

    return None
```

This function rejects blank text, non-numeric text, and numbers outside the valid task range. It also returns the number the user sees, not a list index. A later function can convert `selected_number - 1` when it needs to access the list.

That small choice improves clarity. The user-facing number and the internal list index are related, but they are not the same idea.

### Branch Size And Complexity

A branch is too large when a reader cannot summarize it quickly.

| Symptom | Likely Fix |
|---|---|
| One branch prints, validates, calculates, and saves | Split into a function |
| The same condition appears in several places | Name the rule in a helper function |
| Invalid input falls through silently | Add an explicit `else` or early validation |
| A loop can continue forever by accident | Add a clear stop condition |
| The code is hard to test without typing | Move pure logic away from `input()` |

You are not expected to design perfect programs in Month 01. You are expected to notice where confusion starts.

### Security And Privacy Check

User input is untrusted, even in beginner scripts. That does not mean every beginner program needs advanced security tools. It means your default habits should be cautious.

| Input Situation | Safe Beginner Habit |
|---|---|
| Blank task name | Reject it |
| Extremely long text | Set a reasonable length limit |
| Password, token, or private note | Do not print it back casually |
| File path typed by a user | Treat it carefully in later file lessons |
| Menu choice outside the list | Reject it and show valid options |

For this lesson, keep examples local and fictional. Do not ask learners to type real passwords, private addresses, API keys, or personal records into practice programs.

## 🧰 Debugging Control Flow

When a menu behaves strangely, do not guess randomly. Collect evidence.

```python
choice = input("Choose an option: ")
print(f"DEBUG raw choice: {choice!r}")
```

The `!r` part shows the representation of the value. It can reveal spaces, empty strings, and newline-related surprises.

Use debug prints briefly, then remove them or replace them with proper logging in later lessons. Debug output should not expose private data.

### A Small Investigation Routine

When a branch does not run, ask:

1. What exact value did the program receive?
2. What type is that value?
3. Which condition did I expect to be true?
4. Did earlier code change the value?
5. Is there an `else` branch that explains invalid input?

This routine is slow at first, but it builds the professional habit of proving what happened.

## ⚠️ Common Mistakes

- Forgetting `break` in a `while True` menu.
- Comparing numbers to strings, such as `choice == 1` when `input()` returns `"1"`.
- Letting empty input become valid data.
- Nesting too many conditions instead of using small functions later.
- Changing a list while looping over it without thinking carefully.
- Treating `input()` as trusted just because the program is small.
- Printing raw private input while debugging.
- Using `while True` when a simple `for` loop over known items would be clearer.

## 💡 Reminder

A menu loop should always have a clear exit path, a safe response for invalid input, and small enough branches that a reader can follow the story.

## 🧼 Clean-Code Lens

Use this checklist before keeping an interactive branch:

- Does the branch do one understandable job?
- Is external input stripped and validated before storage?
- Are user-facing numbers separate from internal indexes?
- Does invalid input produce a safe message instead of a crash?
- Can the loop stop clearly?
- Could a pure helper function make the branch easier to test?
- Does debugging output avoid private or sensitive values?

## 🧪 Practice Tasks

1. Add a fourth menu option that clears all tasks after asking for confirmation.
2. Add a priority choice: low, medium, or high.
3. Write a number guessing game that gives "too low" or "too high" hints.
4. Write a loop that asks for study minutes until the user types `done`, then prints the total.
5. Write `parse_task_number(raw_value, task_count)` and test it with valid numbers, blank input, letters, zero, and numbers that are too large.
6. Refactor the menu so showing tasks uses a `format_tasks(tasks)` function.
7. Add a maximum task-name length and reject names that are too long.
8. Write a short debugging note for one invalid-input case using exact input, expected branch, actual branch, and fix.

## ✅ Knowledge Check

1. Why does `input()` usually need validation?
2. What is the difference between `for` and `while`?
3. What does `break` do?
4. Why is empty input a problem in many programs?
5. When does a branch become a good candidate for a function?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: confirmation input, clear list, safe default
END

TASK 2
BEGIN
  CONSIDER: allowed values, validation, task structure
END

TASK 3
BEGIN
  CONSIDER: secret number, loop, comparison, break on success
END

TASK 4
BEGIN
  CONSIDER: sentinel value, numeric conversion, total accumulator
END

TASK 5
BEGIN
  CONSIDER: strip, isdecimal, int conversion, valid range, invalid becomes None
END

TASK 6
BEGIN
  CONSIDER: list input, empty-list message, enumerate, joined lines
END

TASK 7
BEGIN
  CONSIDER: max length, clear message, do not store rejected value
END

TASK 8
BEGIN
  CONSIDER: raw value with repr, condition checked, branch reached, correction
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: user text, known sequence vs open condition, exit loop, bad data, branch size
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: More Control Flow Tools](https://docs.python.org/3.14/tutorial/controlflow.html)
- [Python 3.14 Tutorial: `for` Statements](https://docs.python.org/3.14/tutorial/controlflow.html#for-statements)
- [Python Built-in Function: `input`](https://docs.python.org/3.14/library/functions.html#input)
- [Python Built-in Function: `enumerate`](https://docs.python.org/3.14/library/functions.html#enumerate)

## 🧭 Takeaways

- Control flow lets programs choose and repeat actions.
- `input()` returns text, even when the user types digits.
- Validation protects your program from bad data.
- Loops need a clear reason to continue and a clear way to stop.
- Small helper functions make interactive programs easier to test.
- User input is a trust boundary, even in beginner projects.
