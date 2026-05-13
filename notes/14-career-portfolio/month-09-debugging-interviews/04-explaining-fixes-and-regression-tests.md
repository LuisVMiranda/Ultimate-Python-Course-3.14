# Explaining Fixes And Regression Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a debugging fix as cause, change, and proof.
- Connect a fixed bug to a regression test.
- Use `unittest` to capture the behavior that should not break again.
- Avoid claiming that one test proves the whole system is correct.

## 🧠 Layman Explanation

A regression test is like putting a label on a loose stair after repairing it: "Step here again and make sure it still holds." In debugging interviews, the fix matters, but the proof that the old failure stays fixed often matters just as much.

> Key mental model: a fix without a regression test is a memory; a fix with a test is a repeatable promise.

## 🌍 Why This Matters

Teams pay a high cost when old bugs return. A strong interview answer says what failed, why it failed, what changed, and how the new test protects the behavior. That shows you understand maintainability instead of only the immediate patch.

| Fix Explanation Part | Question It Answers | Example |
|---|---|---|
| Cause | Why did the bug happen? | Empty input caused division by zero. |
| Change | What did you modify? | Validate empty input before averaging. |
| Proof | How do you know? | Add a test for empty input and valid input. |
| Limit | What is not proven? | Does not test every caller or performance path. |

## 📚 Concept Walkthrough

A concise debugging interview explanation can follow this pattern:

1. "The bug happens when..."
2. "The cause is..."
3. "I changed..."
4. "I verified it with..."
5. "This does not yet prove..."

That last sentence is not weakness. It is professional honesty. It tells the interviewer you know the difference between a focused regression test and broad system confidence.

## 💻 Code Example

```python
import unittest


def normalize_tag(raw_tag: str) -> str:
    cleaned = raw_tag.strip().lower().replace(" ", "-")
    if not cleaned:
        raise ValueError("Tag cannot be blank.")
    return cleaned


class NormalizeTagTests(unittest.TestCase):
    def test_normalizes_spaces_and_case(self) -> None:
        self.assertEqual(normalize_tag("  Bug Fix  "), "bug-fix")

    def test_rejects_blank_tag(self) -> None:
        with self.assertRaises(ValueError):
            normalize_tag("   ")


def explain_fix() -> str:
    return (
        "The bug happened when a blank tag became an empty string. "
        "The fix validates the cleaned tag before returning it. "
        "The regression test covers a normal tag and the blank edge case. "
        "It does not prove every tag policy; it protects this specific rule."
    )


if __name__ == "__main__":
    print(explain_fix())
    unittest.main(argv=["debugging-interview"], exit=False)
```

The test names read like interview notes. They describe the behavior, not the implementation trick.

## ⚠️ Common Mistakes

- Saying "I fixed it" without naming the cause.
- Adding a test that does not fail before the fix.
- Testing only the new happy path and ignoring the original bug.
- Overclaiming that two tests prove the entire feature is production-ready.

## 💡 Reminder

Your fix explanation should be specific enough that another developer could write the same regression test.

## 🧼 Clean-Code Lens

- Put validation near the boundary where invalid input becomes clear.
- Name tests after behavior.
- Keep the fixed function small and deterministic.
- Avoid broad exception handling in tests when a specific exception matters.
- State what your test covers and what remains outside scope.

## 🧪 Practice Tasks

1. Write a cause-change-proof-limit explanation for the average-response-time bug from Lesson 02.
2. Add a test for a tag with multiple spaces between words.
3. Explain why a regression test should fail before the fix.
4. Write a limitation sentence for the `normalize_tag` tests.
5. Describe how you would discuss the fix if the interviewer asked about future edge cases.

## ✅ Knowledge Check

1. What is a regression test?
2. Why should the original failing case appear in the test suite?
3. What four parts should a strong fix explanation include?
4. Why are behavior-based test names helpful?
5. What is the risk of saying one focused test proves everything?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: old bug, repeatable check, future protection
END

QUESTION 2
BEGIN
  CONSIDER: proves bug path, prevents return, captures evidence
END

QUESTION 3
BEGIN
  CONSIDER: cause, change, proof, limitation
END

QUESTION 4
BEGIN
  CONSIDER: readable report, intent, interview communication
END

QUESTION 5
BEGIN
  WATCH: overclaiming, narrow coverage, missing callers
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: Exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: More Control Flow Tools](https://docs.python.org/3.14/tutorial/controlflow.html)

## 🧭 Takeaways

- A fix explanation should connect cause, change, proof, and limits.
- Regression tests protect against old bugs returning.
- Good test names improve both code review and interview communication.
- Honest limitations make your answer more credible.

