# Debugging Interview Mindset And Problem Framing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a debugging interview is testing beyond "can you fix this?"
- Turn a vague bug report into expected behavior, actual behavior, and evidence.
- Use a small Python helper to frame a fictional debugging prompt.
- Avoid unsafe, private, or overconfident claims while discussing bugs.

## 🧠 Layman Explanation

A debugging interview is like being asked to fix a confusing recipe while someone watches your thinking. The interviewer usually cares less about instant magic and more about whether you can slow down, read carefully, ask useful questions, and prove that your change actually helps.

> Key mental model: a good debugger explains the map before moving the code.

## 🌍 Why This Matters

Real teams do not want developers who randomly edit files until an error disappears. They want people who can protect user data, reproduce bugs, communicate uncertainty, and leave behind tests so the same bug does not return. In interviews, your debugging process becomes evidence of your professional habits.

| Interview Signal | Weak Response | Strong Response |
|---|---|---|
| Problem framing | "I think I know it." | "Expected output is X, actual output is Y, and the failing input is Z." |
| Evidence | Guessing from memory | Reads the traceback, input, and state. |
| Safety | Uses real private data | Uses fictional or sanitized examples. |
| Fix confidence | "This proves I am job-ready." | "This fixes this case; I would add broader tests next." |

## 📚 Concept Walkthrough

Before changing code, name four things:

| Idea | Meaning | Practical Use |
|---|---|---|
| Symptom | What visibly went wrong | "The summary shows 0 completed tasks." |
| Expected behavior | What should happen | "Completed tasks should be counted." |
| Actual behavior | What happened instead | "The result stays at 0." |
| Evidence | What supports the claim | Input, output, traceback, test failure, or log line. |

This habit helps you avoid overfitting. Overfitting in debugging means fixing only the one example you saw while leaving the real cause untouched.

## 💻 Code Example

```python
from dataclasses import dataclass


PRIVATE_MARKERS = ("password", "secret", "token", "real customer")


@dataclass(frozen=True)
class DebugFrame:
    symptom: str
    expected: str
    actual: str
    evidence: str


def contains_private_marker(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in PRIVATE_MARKERS)


def frame_debug_prompt(frame: DebugFrame) -> list[str]:
    fields = {
        "symptom": frame.symptom,
        "expected": frame.expected,
        "actual": frame.actual,
        "evidence": frame.evidence,
    }
    missing = [name for name, value in fields.items() if not value.strip()]
    if missing:
        raise ValueError(f"Missing debugging fields: {', '.join(missing)}")

    combined = " ".join(fields.values())
    if contains_private_marker(combined):
        raise ValueError("Use fictional or sanitized debugging evidence.")

    return [
        f"Symptom: {frame.symptom}",
        f"Expected: {frame.expected}",
        f"Actual: {frame.actual}",
        f"Evidence: {frame.evidence}",
    ]


if __name__ == "__main__":
    prompt = DebugFrame(
        symptom="Task summary reports zero completed tasks.",
        expected="Two completed tasks should be counted.",
        actual="The completed count is 0.",
        evidence="Fictional input has two tasks marked done=True.",
    )
    for line in frame_debug_prompt(prompt):
        print(line)
```

The example does not fix a bug yet. It teaches the first interview move: organize the situation so the next step is based on evidence.

## ⚠️ Common Mistakes

- Starting with a code change before restating the bug.
- Treating one passing manual check as proof that everything is fixed.
- Using real client, employer, patient, student, financial, or credential data in practice.
- Speaking with more certainty than the evidence supports.

## 💡 Reminder

In a debugging interview, calm structure is part of the answer.

## 🧼 Clean-Code Lens

- Keep the bug frame separate from the later fix.
- Validate prompt fields before producing review notes.
- Use fictional data so practice artifacts are safe to share.
- Prefer small helper functions over one large interview script.
- Name uncertainty clearly: "this suggests" is safer than "this proves."

## 🧪 Practice Tasks

1. Write a fictional bug frame for a todo-list app that shows the wrong remaining-task count.
2. Rewrite a vague report like "it is broken" into symptom, expected behavior, actual behavior, and evidence.
3. Add a new private marker to the code example and explain why it should be blocked.
4. Explain what you would ask before editing the code.
5. Identify one limitation of a single reproduction case.

## ✅ Knowledge Check

1. What is a debugging interview usually testing besides the final fix?
2. Why should expected and actual behavior be separated?
3. What kind of evidence is safe to use in a public practice prompt?
4. What is the risk of changing code before framing the problem?
5. Why should your answer include limitations?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: reasoning, communication, evidence, tests, safety
END

QUESTION 2
BEGIN
  CONSIDER: compare target with result, avoid vague claims
END

QUESTION 3
BEGIN
  CONSIDER: fictional data, sanitized input, no credentials, no real users
END

QUESTION 4
BEGIN
  WATCH: guessing, masking symptom, no reproduction, no test
END

QUESTION 5
BEGIN
  CONSIDER: narrow proof, edge cases, next tests, honest confidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)
- [Official Python 3.14 documentation: Exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Debugging interviews reward structured thinking, not panic edits.
- A bug frame should name symptom, expected behavior, actual behavior, and evidence.
- Safe practice uses fictional or sanitized data.
- A fix is stronger when you can explain what it does and what it does not prove.

