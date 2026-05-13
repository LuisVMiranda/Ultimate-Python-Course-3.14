# Portfolio Toolkit Requirements And Architecture

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Describe an automation toolkit in terms of users, inputs, outputs, and side effects.
- Separate product requirements from implementation details.
- Identify safety, privacy, testing, performance, and handoff requirements before writing code.
- Model a toolkit architecture with small responsibilities.
- Build a requirements summary that can guide later lessons.

## 🧠 Layman Explanation

A portfolio automation toolkit is like a shared workshop tool. It should have a clear label, a safe grip, instructions, and a predictable result. If nobody knows what it is for, what it touches, or when it is dangerous, it is not ready for a team.

> Key mental model: a professional script starts with a work agreement before it starts with code.

## 🌍 Why This Matters

Employers and teammates do not only judge whether your script runs once. They judge whether it can be understood, reviewed, rerun, and trusted. A capstone toolkit is stronger when it states:

- who runs it;
- what folders it may inspect;
- what data it must never expose;
- what side effects it can perform;
- what evidence it leaves behind;
- what tests protect the behavior.

This lesson uses the Automation and Scripting Agent for workflow design, the Cybersecurity Agent for data and path boundaries, the Testing and Quality Agent for proof requirements, the Performance Agent for bounded scans, and the Packaging and Distribution Agent for future handoff needs.

## 📚 Concept Walkthrough

| Architecture Question | Practical Meaning | Portfolio Evidence |
|---|---|---|
| Who uses it? | The operator role and expected skill level | README audience section |
| What does it touch? | Approved workspace, generated files, output folder | path validation rules |
| What can it change? | Dry-run by default, apply only when explicit | plan/apply split |
| What does it record? | JSON evidence and handoff notes | run report schema |
| How is it tested? | Unit tests around risky boundaries | test matrix |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ToolkitRequirement:
    name: str
    user_value: str
    safety_rule: str
    proof_needed: str


def summarize_requirements(requirements: tuple[ToolkitRequirement, ...]) -> list[str]:
    summary: list[str] = []
    for requirement in requirements:
        summary.append(
            f"{requirement.name}: {requirement.user_value} | "
            f"safety={requirement.safety_rule} | proof={requirement.proof_needed}"
        )
    return summary


def main() -> None:
    requirements = (
        ToolkitRequirement(
            name="dry-run planning",
            user_value="teammates can review changes before applying them",
            safety_rule="default mode must not mutate files",
            proof_needed="test dry-run leaves generated files in place",
        ),
        ToolkitRequirement(
            name="workspace boundary",
            user_value="the tool only works inside an approved project folder",
            safety_rule="reject filesystem roots and outside paths",
            proof_needed="test outside path returns blocked status",
        ),
        ToolkitRequirement(
            name="run evidence",
            user_value="operators can explain what happened after each run",
            safety_rule="report only safe metadata, not private file contents",
            proof_needed="test JSON schema and redacted display paths",
        ),
    )
    for line in summarize_requirements(requirements):
        print(line)


if __name__ == "__main__":
    main()
```

This example is small, but it teaches a serious habit: each feature carries user value, a safety rule, and a way to prove it.

## ⚠️ Common Mistakes

- Starting with a file delete loop before defining the allowed workspace.
- Treating a README as decoration instead of an operator contract.
- Forgetting to name the person who will run the tool.
- Recording absolute private paths in portfolio evidence.
- Claiming the tool is safe without tests that cover blocked behavior.

## 💡 Reminder

Requirements are not bureaucracy when side effects are involved. They are the checklist that keeps a useful script from becoming a risky script.

## 🧼 Clean-Code Lens

- Give each requirement one clear reason to exist.
- Connect every side effect to a safety rule.
- Prefer small dataclasses for planning information.
- Keep evidence focused on metadata rather than private contents.
- Design tests before the risky branch becomes complex.

## 🧪 Practice Tasks

1. Add a requirement for a `--limit` option that bounds filesystem scanning.
2. Add a requirement for operator names in reports.
3. Write a requirement that protects secrets in environment variables.
4. Turn one requirement into a test name.
5. Draft a one-paragraph toolkit purpose statement for a portfolio README.

## ✅ Knowledge Check

1. Why should a toolkit requirement include user value?
2. What is the difference between a safety rule and proof needed?
3. Why is dry-run behavior important for destructive automation?
4. Why should reports avoid private file contents?
5. What makes a requirement useful for later tests?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: user, side effect, safety rule, proof, README
  WATCH: private paths, vague claims, missing dry-run behavior
  REVIEW: requirement name, operator value, testable outcome
END
```

## 🔗 Resources

- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A portfolio toolkit needs a clear work agreement before implementation.
- Good requirements connect value, safety, and proof.
- The safest architecture separates planning, applying, evidence, and handoff.
