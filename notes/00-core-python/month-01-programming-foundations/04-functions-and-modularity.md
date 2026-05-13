# 04 - Functions and Modularity

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why functions exist in everyday language.
- Write functions with parameters, return values, and clear names.
- Separate input/output code from calculation and decision logic.
- Design simple function contracts before writing the body.
- Avoid common beginner problems such as hidden globals and mutable defaults.
- Build small helper functions that are easier to test, debug, and reuse.

## 🧠 Layman Explanation

A function is a named mini-recipe. Instead of writing the same steps again and
again, you give the steps a name and call that name when you need the work done.

If a full program is a small kitchen, a function is one recipe card: it says what
ingredients it needs, what steps it performs, and what result it gives back.

> Mental model: a good beginner function should do one understandable job, take
> the information it needs, and return a result the rest of the program can use.

This matters because programs become hard to understand when every action is
written in one long block. Functions let you turn a messy list of steps into
named ideas.

## 🌍 Why This Matters

Professional developers rarely write one long script from top to bottom. They
divide work into smaller pieces because smaller pieces are easier to:

- Read during code review.
- Test without clicking through menus.
- Debug when one behavior is wrong.
- Reuse in a terminal app, web app, data script, or background job.
- Replace when requirements change.
- Explain to another developer.

Functions are the first major step from "code that runs" to "code that can
grow." A future employer does not only care that your program prints the right
answer once. They care whether your code can be maintained safely after the first
version.

## 📚 Function Anatomy

| Part | Meaning | Example |
|---|---|---|
| Function name | The label for the reusable behavior | `calculate_total` |
| Parameter | A named input the function receives | `price` |
| Argument | The actual value passed during a call | `19.99` |
| Return value | The result the function gives back | `return total` |
| Body | The indented steps inside the function | calculation lines |
| Call | Asking the function to run | `calculate_total(19.99, 0.08)` |
| Side effect | A change outside the returned result | printing, saving, changing a list |

### Parameters vs Arguments

People often mix up these words. The difference is small but useful:

| Word | Plain Meaning | Code Example |
|---|---|---|
| Parameter | The placeholder name in the function definition | `name` in `def greet(name):` |
| Argument | The real value passed when calling the function | `"Ravi"` in `greet("Ravi")` |

```python
def greet(name: str) -> str:
    return f"Hello, {name}!"


message = greet("Ravi")
print(message)
```

The function does not print directly. It returns text. That makes it easier to
reuse in a terminal program, web app, email, or test.

## 💻 From Repetition To Function

Repeated code:

```python
price = 10
tax_rate = 0.08
total = price + (price * tax_rate)
print(total)

price = 25
tax_rate = 0.08
total = price + (price * tax_rate)
print(total)
```

Function version:

```python
def calculate_total(price: float, tax_rate: float) -> float:
    return price + (price * tax_rate)


print(calculate_total(10, 0.08))
print(calculate_total(25, 0.08))
```

The function version has a name for the idea. That name matters because humans
read code more often than they write it.

## 💻 A Practical Task Helper Example

The Month 01 capstone is a personal task and notes tracker. Functions help you
build that kind of project without turning it into one giant menu script.

```python
def normalize_task_title(raw_title: str) -> str:
    title = raw_title.strip()
    if not title:
        raise ValueError("Task title cannot be empty.")
    return title


def parse_priority(raw_priority: str) -> str:
    priority = raw_priority.strip().lower()
    allowed_priorities = {"low", "medium", "high"}

    if priority not in allowed_priorities:
        raise ValueError("Priority must be low, medium, or high.")

    return priority


def format_task(title: str, priority: str, is_done: bool) -> str:
    marker = "x" if is_done else " "
    return f"[{marker}] {title} ({priority})"


title = normalize_task_title("  Read Python docs  ")
priority = parse_priority("High")
print(format_task(title, priority, False))
```

Notice the separation:

| Function | Job | Side Effects? |
|---|---|---|
| `normalize_task_title` | Cleans and validates a task title | No |
| `parse_priority` | Converts outside text into an allowed value | No |
| `format_task` | Creates display text | No |
| `print` line | Sends text to the screen | Yes |

The helper functions return values instead of asking for input or printing. That
makes them easy to test and easy to reuse later.

## 🧾 Function Contracts

A function contract is the promise around a function: what it needs, what it
returns, what it may change, and what it rejects.

Beginners often think the code inside the function is the whole story.
Professionals also care about the contract around it.

| Contract Part | Question | Example |
|---|---|---|
| Purpose | What job does this function do? | Format one task for display |
| Inputs | What values does it need? | `title`, `priority`, `is_done` |
| Output | What value does it return? | Display string |
| Side effects | What outside world does it change? | None |
| Errors | What bad input should it reject? | Empty title |

The best beginner functions have boring contracts. They take values, return
values, and avoid surprise side effects.

### Contract-First Example

Write the contract before writing the body:

```python
def calculate_study_progress(completed_hours: float, goal_hours: float) -> float:
    """Return progress as a percentage from 0.0 to 100.0."""
    if completed_hours < 0:
        raise ValueError("completed_hours cannot be negative.")
    if goal_hours <= 0:
        raise ValueError("goal_hours must be greater than zero.")

    progress = (completed_hours / goal_hours) * 100
    return min(progress, 100.0)
```

This example introduces a professional habit: invalid input should not quietly
create nonsense. A zero-hour goal cannot produce meaningful progress.

## 🧩 Modular Thinking

Modularity means splitting a program into pieces with clear responsibilities.
Month 01 programs are small, but you can still practice the habit.

| Program Responsibility | Good Function Boundary | Avoid |
|---|---|---|
| Input | Collect raw text in one place | Calling `input()` inside every helper |
| Validation | Convert and reject bad values | Trusting raw text everywhere |
| Calculation | Return computed values | Printing instead of returning |
| Formatting | Build user-facing strings | Mixing display text into calculations |
| Storage | Save or load data later | Hard-coding file work into menu logic |

Here is a small weekly-study planner split into testable pieces:

```python
def calculate_weekly_hours(hours_per_day: float, study_days: int) -> float:
    if hours_per_day < 0:
        raise ValueError("hours_per_day cannot be negative.")
    if study_days < 0 or study_days > 7:
        raise ValueError("study_days must be between 0 and 7.")

    return hours_per_day * study_days


def choose_study_label(total_hours: float) -> str:
    if total_hours == 0:
        return "rest week"
    if total_hours < 5:
        return "light practice"
    if total_hours < 10:
        return "steady progress"
    return "intensive study"


def build_weekly_summary(hours_per_day: float, study_days: int) -> str:
    total_hours = calculate_weekly_hours(hours_per_day, study_days)
    label = choose_study_label(total_hours)
    return f"{total_hours:.1f} hours planned: {label}"


print(build_weekly_summary(1.5, 4))
```

`build_weekly_summary()` coordinates the smaller helpers. It does not need to
know every detail; it asks each helper to do one focused job.

## 🧪 Testing Small Functions

You do not need a full testing course to understand why functions help. A
function that receives values and returns values can be checked directly.

```python
def is_valid_priority(priority: str) -> bool:
    return priority.strip().lower() in {"low", "medium", "high"}


assert is_valid_priority("low")
assert is_valid_priority(" HIGH ")
assert not is_valid_priority("urgent")
assert not is_valid_priority("")
```

Later you will use `unittest` and other tools more deeply. For now, notice that
these checks do not need a menu, keyboard input, or a real file. That is the
power of a clean function boundary.

Python 3.14 also adds more expressive `unittest` assertions for checking whether
strings start or end with expected text. You do not need them for every beginner
test, but seeing them now helps you connect functions to future quality habits.

```python
import unittest


def format_status(task_title: str, is_done: bool) -> str:
    marker = "DONE" if is_done else "TODO"
    return f"{marker}: {task_title.strip()}"


class FormatStatusTests(unittest.TestCase):
    def test_done_status_starts_with_done_marker(self) -> None:
        self.assertStartsWith(format_status("Read docs", True), "DONE:")

    def test_open_status_ends_with_title(self) -> None:
        self.assertEndsWith(format_status("Practice functions", False), "functions")


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Printing inside every function instead of returning useful values.
- Using vague names like `do_stuff`, `thing`, or `process`.
- Making one function handle input, validation, calculation, display, and saving.
- Forgetting to call the function after defining it.
- Depending on global variables when parameters would be clearer.
- Mutating a list or dictionary inside a function without making that side
  effect obvious.
- Catching errors too broadly and hiding the actual bug.
- Writing type hints that do not match what the function really returns.

### Mutable Default Warning

Avoid using a mutable value like `[]` as a default parameter. Python creates that
default once, not fresh for each call.

```python
def add_tag(tag: str, existing_tags: list[str] | None = None) -> list[str]:
    if existing_tags is None:
        existing_tags = []

    clean_tag = tag.strip().lower()
    if clean_tag and clean_tag not in existing_tags:
        existing_tags.append(clean_tag)

    return existing_tags
```

This pattern is safer because each call without an existing list gets a fresh
list inside the function.

## 💡 Reminder

If you cannot name a function clearly, you probably have not decided exactly what
job it should do.

## 🧼 Clean-Code Lens

Use this checklist before keeping a function:

- Can you explain the function in one sentence?
- Does the name describe the result or action?
- Are all required inputs passed as parameters?
- Does it return a value when the caller needs a value?
- Does it avoid surprising side effects?
- Does it validate values that would make the result meaningless?
- Could you test it without typing into `input()`?
- Would splitting it reduce branching, repetition, or confusion?

## 🔐 Safety And Privacy Lens

Functions can protect programs from unsafe habits early.

- Keep raw user input at the edge of the program.
- Convert and validate raw text before passing it deeper.
- Do not print private notes, file paths, or personal identifiers in debug
  messages.
- Do not let helper functions quietly read or write files unless that is their
  explicit job.
- Prefer small functions that make risky operations visible.

For Month 01, the main security lesson is simple: outside text is not trusted
just because your own program received it.

## 🧭 Design Review Questions

Before keeping a function, ask:

1. What is this function's one job?
2. What values must the caller provide?
3. What value does the caller receive back?
4. What errors should be raised or handled?
5. What side effects happen, if any?
6. Can the function be tested without the whole program running?
7. Would a beginner understand the name after reading the call site?

## 🧪 Practice Tasks

1. Write `calculate_study_goal(hours_per_week, weeks)` that returns total study
   hours.
2. Write `format_task(task_name, is_done)` that returns display text like
   `[x] Read docs`.
3. Rewrite part of the lesson 03 menu program so showing tasks is handled by a
   function.
4. Write `is_valid_priority(priority)` that accepts only `low`, `medium`, or
   `high`.
5. Write `normalize_note_title(raw_title)` that strips extra spaces and rejects
   an empty title.
6. Write `calculate_completion_rate(done_count, total_count)` that rejects a
   negative count and handles a zero total safely.
7. Write three `assert` checks for one helper function.
8. Review one function you wrote earlier and list its inputs, output, side
   effects, and possible errors.

## ✅ Knowledge Check

1. Why are functions useful in larger programs?
2. What is the difference between a parameter and an argument?
3. Why is returning a value often better than printing inside a function?
4. What is a side effect?
5. Why is `existing_tags=None` safer than `existing_tags=[]` for a default
   parameter?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: numeric parameters, multiplication, returned total
END

TASK 2
BEGIN
  CONSIDER: boolean status, conditional marker, display string
END

TASK 3
BEGIN
  CONSIDER: list input, enumerate, formatting responsibility
END

TASK 4
BEGIN
  CONSIDER: normalized text, allowed set, boolean result
END

TASK 5
BEGIN
  CONSIDER: strip, empty-title rejection, returned clean title
END

TASK 6
BEGIN
  CONSIDER: count validation, zero-total branch, percentage result
END

TASK 7
BEGIN
  CONSIDER: normal case, boundary case, invalid case
END

TASK 8
BEGIN
  CONSIDER: contract, side effects, errors, testability
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: reuse, named input, passed value, testability, outside change, fresh list
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Defining Functions](https://docs.python.org/3.14/tutorial/controlflow.html#defining-functions)
- [Python 3.14 Tutorial: More on Defining Functions](https://docs.python.org/3.14/tutorial/controlflow.html#more-on-defining-functions)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [PEP 8: Function and Variable Names](https://peps.python.org/pep-0008/#function-and-variable-names)
- [Python Type Hints Cheat Sheet](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html)

## 🧭 Takeaways

- Functions give names to reusable behavior.
- Parameters bring information in; return values send information out.
- Small functions are easier to test, debug, and explain.
- Separate input, validation, calculation, formatting, and output when possible.
- Function contracts help you design before you type.
- Good function names reduce the need for comments.
