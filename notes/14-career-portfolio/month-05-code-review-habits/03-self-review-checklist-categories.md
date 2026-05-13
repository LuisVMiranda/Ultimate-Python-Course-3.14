# 03 - Self-Review Checklist Categories

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a practical self-review checklist.
- Separate checklist items into useful categories.
- Avoid checklist theater.
- Store checklist rules as structured Python data.
- Explain how checklists support portfolio credibility.

## 🧠 Layman Explanation

A checklist is a guardrail. It does not drive the car for you, but it reminds you to check mirrors, signals, speed, and fuel before a trip.

For code, a checklist should cover the things beginners often forget: tests, names, edge cases, privacy, generated files, dependencies, and documentation.

> Mental model: a checklist is useful when it changes what you inspect, not when it only creates paperwork.

## 🌍 Why This Matters

A portfolio reviewer may not run every project deeply. Your checklist evidence can show that you reviewed the work with professional concerns in mind. That matters for interviews, mentor feedback, and public project pages.

| Category | Review Question | Example Evidence |
|---|---|---|
| Correctness | Does it produce the right result? | Test output or sample run |
| Maintainability | Can a reader follow it? | Clear function names |
| Safety | Could it harm data or leak secrets? | Private-marker scan |
| Testing | Are important paths checked? | `unittest` or manual checklist |
| Documentation | Can someone try it? | README usage section |

## 📚 Concept Walkthrough

| Checklist Part | Good Version | Weak Version |
|---|---|---|
| Category | `privacy` | `misc` |
| Question | "Does sample data avoid real personal details?" | "Looks okay?" |
| Required evidence | "Fictional entries in sample JSON" | "Done" |
| Blocking rule | "Secrets block publication" | "Maybe fix later" |

Strong checklist items are specific enough that two reviewers would usually agree on whether they were checked.

## 💻 Code Example

This example keeps checklist rules as structured data and reports missing evidence.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ChecklistItem:
    category: str
    question: str
    required_evidence: str
    blocks_publication: bool


def missing_evidence(items: tuple[ChecklistItem, ...], evidence_by_category: dict[str, str]) -> list[str]:
    findings: list[str] = []
    for item in items:
        evidence = evidence_by_category.get(item.category, "").strip()
        if not evidence:
            findings.append(f"{item.category}: missing evidence for {item.question}")
    return findings


items = (
    ChecklistItem("tests", "Do important validation paths have checks?", "test output", True),
    ChecklistItem("privacy", "Does sample data avoid real personal details?", "fictional data note", True),
    ChecklistItem("docs", "Can another beginner run the project?", "README usage section", False),
)

evidence = {"tests": "Five validation tests pass.", "docs": "README has setup and usage."}
print(missing_evidence(items, evidence))
```

The missing privacy evidence should stop publication until it is handled.

## ⚠️ Common Mistakes

- Making every checklist item optional.
- Asking vague questions that cannot be verified.
- Forgetting documentation and privacy categories.
- Treating a checklist as a substitute for running the project.
- Keeping checklist results only in your head.

## 💡 Reminder

A checklist should make review decisions visible.

## 🧼 Clean-Code Lens

- Use clear category names.
- Store blocking rules explicitly.
- Keep checklist data separate from report formatting.
- Prefer small review functions over a long script.
- Make missing evidence easy to read.

## 🧪 Practice Tasks

1. Add a `performance` checklist item.
2. Add a `scope` checklist item that warns about oversized changes.
3. Add evidence for the privacy category.
4. Change the function so it returns blockers and warnings separately.
5. Write a short note explaining why "misc" is a weak category.

## ✅ Knowledge Check

1. What makes a checklist item useful?
2. Why should privacy be a review category?
3. Why separate blockers from warnings?
4. Why store evidence by category?
5. What is checklist theater?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: specific, observable, evidence, action
END

QUESTION 2
BEGIN
  CONSIDER: public portfolio, real personal data, secrets, trust
END

QUESTION 3
BEGIN
  CONSIDER: stop publication, improvement note, priority
END

QUESTION 4
BEGIN
  CONSIDER: repeatable review, clear report, missing evidence
END

QUESTION 5
BEGIN
  CONSIDER: paperwork, no inspection, no behavior change
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: dictionaries](https://docs.python.org/3.14/tutorial/datastructures.html#dictionaries)
- [GitHub Docs: Reviewing proposed changes in a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)

## 🧭 Takeaways

- Good checklists create visible review decisions.
- Categories help learners inspect more than formatting.
- Missing privacy or test evidence should be handled before publication.

