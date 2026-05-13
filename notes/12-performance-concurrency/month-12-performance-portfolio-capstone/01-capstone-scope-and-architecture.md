# Capstone Scope And Architecture

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define a realistic performance capstone without making it too large.
- Separate data loading, validation, enrichment, concurrency, reporting, and testing.
- Explain why portfolio projects need evidence, not just impressive feature lists.
- Identify the safety boundaries that keep a performance project professional.

## 🧠 Layman Explanation

A capstone is like a final kitchen service after months of practicing individual recipes. You do not cook every dish ever invented. You choose a focused menu, prepare ingredients safely, use the right station for each job, and prove the food reached the table correctly.

> Key mental model: a strong performance portfolio project is small enough to explain and complete, but realistic enough to show judgment.

## 🌍 Why This Matters

Employers and reviewers do not only ask "can this person write async code?" They ask whether you can choose a design, explain tradeoffs, avoid unsafe shortcuts, and prove the result works. A tidy concurrent toolkit can show all of that if its architecture is visible.

| Capstone Boundary | What It Means | Why It Helps |
|---|---|---|
| Fictional local data | No private production records | Keeps the project safe to publish. |
| Small modules | One responsibility per function | Makes review and testing easier. |
| Explicit execution model | Sequential, async, thread, queue, cache | Shows that concurrency is chosen, not sprinkled in. |
| Generated reports | Output under a contained folder | Prevents accidental writes to user folders. |
| Evidence notes | Tests, benchmark limits, next steps | Turns code into portfolio proof. |

## 📚 Concept Walkthrough

The final toolkit should have these layers:

1. Fixture builder: creates small fictional records.
2. Validator: rejects malformed records before work begins.
3. Summarizer: produces deterministic counts.
4. Enricher: simulates I/O work with `asyncio`.
5. Report preparer: uses bounded thread workers for independent formatting tasks.
6. Cache: avoids repeating pure calculations.
7. Writer: stores JSON artifacts under `generated/`.
8. Tests and benchmark helpers: verify behavior and measure cautiously.

Architecture is not decoration. It is how you keep concurrency from becoming a tangle.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolkitPlan:
    name: str
    input_source: str
    output_folder: Path
    execution_models: tuple[str, ...]
    safety_rules: tuple[str, ...]


def build_plan() -> ToolkitPlan:
    return ToolkitPlan(
        name="fictional-support-performance-toolkit",
        input_source="local fictional ticket records",
        output_folder=Path("generated/month12-concurrent-toolkit"),
        execution_models=("sequential validation", "async fake enrichment", "bounded thread queue", "cached summaries"),
        safety_rules=(
            "no live network calls",
            "no shell execution",
            "no secrets or private records",
            "generated output only",
        ),
    )


def describe_plan(plan: ToolkitPlan) -> str:
    models = ", ".join(plan.execution_models)
    rules = "; ".join(plan.safety_rules)
    return f"{plan.name}: {models}. Safety: {rules}."


if __name__ == "__main__":
    print(describe_plan(build_plan()))
```

## ⚠️ Common Mistakes

- Building a capstone that tries to demonstrate every performance technique at once.
- Adding threads or async tasks before defining the workload.
- Using real customer data to make the project look realistic.
- Writing generated files wherever the user runs the script.
- Treating benchmark numbers as more important than correctness.

## 💡 Reminder

The capstone is a professional argument: here is the problem, here is the design, here is the evidence, and here are the limits.

## 🧼 Clean-Code Lens

- Name the workload before choosing concurrency.
- Keep validation before enrichment.
- Keep output writing behind one function.
- Prefer immutable records for fixture data.
- Document safety rules where a reviewer can see them.

## 🧪 Practice Tasks

1. Write a one-paragraph scope statement for the toolkit.
2. List three things the toolkit intentionally will not do.
3. Add one new safety rule to the `ToolkitPlan`.
4. Explain which layer should own JSON writing.
5. Sketch the smallest useful report artifact.

## ✅ Knowledge Check

1. Why should the capstone use fictional local records?
2. What is the risk of choosing an execution model before defining the workload?
3. Why should output stay under `generated/`?
4. What makes a performance capstone useful as portfolio evidence?
5. Which layer should reject malformed records?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: publishable safety, workload first, contained artifacts, evidence plus limits, validation layer
  WATCH: architecture explains tradeoffs before code grows
END

PRACTICE
BEGIN
  INCLUDE: scope, non-goals, safety rule, writer boundary, report fields
  AVOID: private data, live services, broad rewrites
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Scope is part of engineering quality.
- A portfolio project should be safe to run and safe to publish.
- Architecture makes concurrency easier to reason about.
- Reports should carry evidence and limitations.
- The final month integrates prior skills instead of re-teaching every detail.
