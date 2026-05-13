# Capstone Scope, Architecture, and Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define a realistic fintech capstone that is useful but not overclaimed.
- Split the project into small modules with clear responsibilities.
- Identify financial, privacy, security, testing, and performance boundaries.
- Write a project plan that a code reviewer can understand.

## 🧠 Layman Explanation

A capstone is like a final workshop project. It should prove that you can combine skills, not that you can build an entire bank.

For this realm, the strongest beginner portfolio project is a small local toolkit that handles fictional finance records carefully. It should import data, check calculations, report mismatches, create evidence, and avoid leaking private fields.

> Key mental model: a fintech capstone earns trust by showing clear boundaries, not by pretending to solve every financial problem.

## 🌍 Why This Matters

Finance software is judged by correctness, traceability, privacy, and explainability. A project that only prints totals is weaker than a project that explains where totals came from, what was excluded, what needs review, and what tests protect the behavior.

| Capstone Area | Professional Signal |
|---|---|
| Scope statement | Shows the developer knows what the tool does and does not do |
| Module boundaries | Makes the project easier to review and maintain |
| Local fictional data | Avoids secrets, real accounts, and privacy exposure |
| Audit evidence | Shows traceability for important actions |
| Test plan | Shows that behavior can be repeated and checked |

This project should be framed as educational engineering evidence. It is not financial advice, banking infrastructure, tax guidance, investment analysis, legal advice, or compliance certification.

## 📚 Concept Walkthrough

| Module | Responsibility | Boundary |
|---|---|---|
| `money.py` | Parse and round money values | No binary floats for money |
| `ledger.py` | Load fictional transactions | Validate required fields |
| `reconcile.py` | Compare ledger and statement rows | Produce review findings, not accusations |
| `audit.py` | Build tamper-evident local events | Evidence only, not legal proof |
| `report.py` | Write minimized summaries | Exclude private fields |
| `cli.py` | Connect user commands to modules | Validate paths and arguments |
| `tests/` | Protect expected behavior | Use deterministic fictional fixtures |

Good architecture makes the later code less dramatic. Each part has one job, and the CLI coordinates those jobs instead of hiding business logic inside command parsing.

## 💻 Code Example

The first code artifact can be a planning helper that turns capstone requirements into reviewable module cards.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModuleCard:
    name: str
    responsibility: str
    risk_boundary: str
    proof: str


def build_capstone_plan() -> list[ModuleCard]:
    return [
        ModuleCard("money.py", "Parse and quantize money values", "No float money math", "Decimal unit tests"),
        ModuleCard("ledger.py", "Load fictional CSV transactions", "Reject missing IDs and bad amounts", "Fixture tests"),
        ModuleCard("reconcile.py", "Compare ledger and statement references", "Findings are review prompts", "Mismatch tests"),
        ModuleCard("audit.py", "Create hash-linked audit events", "Tamper-evident, not tamper-proof", "Chain validation tests"),
        ModuleCard("report.py", "Write minimized JSON summaries", "No raw account labels or private notes", "Leak tests"),
        ModuleCard("cli.py", "Expose safe local commands", "No live services or secrets", "CLI smoke tests"),
    ]


def render_plan(cards: list[ModuleCard]) -> str:
    lines = ["Fintech capstone module plan", ""]
    for card in cards:
        lines.append(f"- {card.name}: {card.responsibility}")
        lines.append(f"  Boundary: {card.risk_boundary}")
        lines.append(f"  Proof: {card.proof}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(render_plan(build_capstone_plan()))
```

This is not the whole capstone. It is the project map that keeps the build honest.

## ⚠️ Common Mistakes

- Calling the project a banking platform when it is a local educational toolkit.
- Mixing import, reconciliation, reporting, and CLI code in one large file.
- Using real bank exports, real account names, or real customer records.
- Treating hash chains as legal proof instead of engineering evidence.
- Forgetting that a portfolio README must explain limits as clearly as features.

## 💡 Reminder

Before writing features, write the boundaries that will keep the features believable.

## 🧼 Clean-Code Lens

- Give every module one main responsibility.
- Keep domain logic separate from command-line parsing.
- Use fictional local fixtures for examples and tests.
- Name risks directly in comments, docs, and reports.
- Prefer small, reviewable functions over a single clever script.

## 🧪 Practice Tasks

1. Add a `config.py` module card that stores report schema constants.
2. Add one explicit proof item for performance, such as bounded input size.
3. Write a three-sentence project scope statement.
4. List three things the capstone must never claim.
5. Explain why local fictional fixtures are safer than live provider calls.

## ✅ Knowledge Check

1. Why is scope control especially important in finance projects?
2. What should the CLI module avoid owning?
3. Why should reconciliation findings be review prompts instead of conclusions?
4. What does a hash-linked audit event prove in this educational project?
5. Why are fictional fixtures part of the security model?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: trust, regulation, user harm, overclaiming
END

QUESTION 2
BEGIN
  CONSIDER: business logic, calculations, report decisions
END

QUESTION 3
BEGIN
  CONSIDER: false positives, human review, no accusation
END

QUESTION 4
BEGIN
  CONSIDER: local tamper evidence, ordered records, not legal proof
END

QUESTION 5
BEGIN
  CONSIDER: no real accounts, no secrets, repeatable tests
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 module documentation](https://docs.python.org/3.14/tutorial/modules.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A strong fintech portfolio project is careful, limited, and explainable.
- Architecture should make correctness, privacy, and testing visible.
- Honest boundaries make the project more professional, not less impressive.
