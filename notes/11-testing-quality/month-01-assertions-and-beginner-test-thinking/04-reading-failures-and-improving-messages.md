# Reading Failures And Improving Messages

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read an assertion failure without panic.
- Identify expected value, actual value, and failed rule.
- Add helpful assertion messages.
- Improve production error messages for learners and users.
- Use a failure as feedback rather than as a dead end.

## 🧠 Layman Explanation

A failing test is not the computer being rude. It is the computer pointing to a promise that was broken. Your job is to read the failure and ask a calm question: "Was my expectation wrong, or is the code wrong?"

Good failure messages save time. They name the rule that failed and include enough context to guide the next step. They should not expose private data or giant internal details.

> Key mental model: a failure message should help you find the next decision.

## 🌍 Why This Matters

In real teams, tests often fail in CI, during code review, or after a refactor. Developers who can read failures carefully fix problems faster and avoid changing tests just to make the red mark disappear.

| Failure Clue | What To Ask |
|---|---|
| Expected and actual differ | Which value represents the rule? |
| Wrong exception type | Did validation fail at the right boundary? |
| No exception raised | Did the code accept unsafe input? |
| Vague message | Can the check explain the rule better? |
| Private data in message | Can the message be useful without leaking details? |

## 📚 Concept Walkthrough

Assertion messages are optional, but they help when the comparison is not self-explanatory. Keep messages specific to the rule, not the implementation.

| Weak Message | Better Message |
|---|---|
| `bad` | `high priority tickets should use the HIGH label` |
| `wrong` | `empty owner names should be rejected` |
| `failed` | `turnaround days should never be negative` |
| raw customer text | `ticket note should be within the allowed length` |

## 💻 Code Example: Useful Assertion Messages

Save this as `failure_messages.py`.

```python
def turnaround_days(opened_day: int, closed_day: int) -> int:
    if opened_day < 1 or closed_day < 1:
        raise ValueError("days must be positive")
    if closed_day < opened_day:
        raise ValueError("closed day cannot be before opened day")
    return closed_day - opened_day


def run_checks() -> None:
    assert turnaround_days(1, 1) == 0, "same-day work should take zero days"
    assert turnaround_days(2, 5) == 3, "turnaround is closed day minus opened day"

    try:
        turnaround_days(6, 4)
    except ValueError as error:
        assert "before opened" in str(error), "error should explain reversed dates"
    else:
        raise AssertionError("reversed dates should raise ValueError")


if __name__ == "__main__":
    run_checks()
    print("Failure-message checks passed.")
```

The assertions describe the behavior. The exception message avoids exposing private ticket details while still explaining the invalid relationship.

## ⚠️ Common Mistakes

- Changing the expected value without understanding the rule.
- Writing assertion messages that only say "wrong."
- Copying raw user input into failure messages.
- Ignoring the difference between a failure and an error.
- Fixing production code and forgetting to keep a regression check.

## 💡 Reminder

A test failure is a question: "Which promise changed, and should it have?"

## 🧼 Clean-Code Lens

- Keep messages about rules, not blame.
- Include enough context to debug.
- Avoid leaking private or full user-provided values.
- Prefer exact expected values for deterministic logic.
- Add a regression check when a failure reveals a real bug.

## 🧪 Practice Tasks

1. Add messages to three existing assertions.
2. Rewrite one vague message so it names the rule.
3. Create a failing check intentionally, then explain expected versus actual.
4. Fix the code or the expectation after deciding which one was wrong.
5. Remove private sample data from a failure message while keeping it useful.

## ✅ Knowledge Check

1. What two questions should you ask when a test fails?
2. Why is "wrong" a weak assertion message?
3. What is risky about putting raw user text in a failure message?
4. What does a regression check protect against?
5. Why should you avoid changing a test just to make it pass?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  INCLUDE: expected, actual, rule name, privacy-safe message
  DECIDE: code wrong or expectation wrong
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: expectation vs code, specific rule, data leakage, bug returns, false confidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: the assert statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-assert-statement)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: traceback](https://docs.python.org/3.14/library/traceback.html)

## 🧭 Takeaways

- Failing tests are feedback.
- Good messages name the broken rule.
- Privacy still matters in test output.
- A real bug fix deserves a saved regression check.
