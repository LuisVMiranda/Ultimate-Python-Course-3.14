# Portfolio Scope And Question Design

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a data portfolio question that is useful, focused, and safe to publish.
- Separate a business decision from a curiosity question.
- Define an audience, decision, metric, limitation, and publication boundary.
- Reject questions that require private or sensitive data.
- Create a small question register in Python.

## 🧠 Layman Explanation

A portfolio project is not just a folder of charts. It is a small proof that you can turn a question into evidence without misleading people or exposing data that should stay private.

Think of the project question like a job ticket. If the ticket says "look at the data," nobody knows what done means. If it says "help the support manager decide which customer segment needs retention review next month," the analysis has a direction.

> Key mental model: a strong data question names the decision, the audience, the metric, and the boundary.

## 🌍 Why This Matters

Hiring managers do not only inspect whether a chart is pretty. They look for judgment: did you ask a useful question, use appropriate data, protect privacy, explain limitations, and make the work reproducible?

This month uses synthetic customer-retention data because it resembles common analyst work without requiring real customer records. The same planning habits apply to public datasets, internal reports, and portfolio notebooks.

## 📚 Concept Walkthrough

| Planning Item | Plain Meaning | Professional Check |
|---|---|---|
| Audience | Who needs the answer | Avoid writing for "everyone" |
| Decision | What action the evidence supports | Avoid vague curiosity projects |
| Metric | The number used to compare options | Define the calculation before coding |
| Boundary | What the project will not claim | Prevent overreach |
| Publication safety | What can be shown publicly | Exclude private fields and tiny groups |

A good capstone question for this month is:

> Which customer segment shows the highest retention risk, and what evidence should a manager review before changing outreach priorities?

That question is narrow enough to analyze, realistic enough for a job portfolio, and safe enough to publish with synthetic aggregate data.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


PRIVATE_TERMS = ("name", "email", "phone", "address", "comment", "ssn")


@dataclass(frozen=True)
class PortfolioQuestion:
    audience: str
    decision: str
    primary_metric: str
    data_boundary: str
    limitation: str


def contains_private_terms(text: str) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in PRIVATE_TERMS)


def validate_question(question: PortfolioQuestion) -> None:
    fields = [
        question.audience,
        question.decision,
        question.primary_metric,
        question.data_boundary,
        question.limitation,
    ]
    if any(not value.strip() for value in fields):
        raise ValueError("Every portfolio question field must be filled.")
    if contains_private_terms(" ".join(fields)):
        raise ValueError("The portfolio question depends on private-looking data.")
    if "decide" not in question.decision.lower() and "prioritize" not in question.decision.lower():
        raise ValueError("The decision should name an action such as decide or prioritize.")


def describe_question(question: PortfolioQuestion) -> str:
    validate_question(question)
    return (
        f"Audience: {question.audience}\n"
        f"Decision: {question.decision}\n"
        f"Metric: {question.primary_metric}\n"
        f"Boundary: {question.data_boundary}\n"
        f"Limitation: {question.limitation}"
    )


candidate = PortfolioQuestion(
    audience="Customer success manager",
    decision="Prioritize which segment needs retention review next month",
    primary_metric="retention risk score",
    data_boundary="Synthetic account-level records with no personal identifiers",
    limitation="The project identifies review priorities, not causal proof.",
)

print(describe_question(candidate))
```

This small register is not busywork. It creates a written contract before the analysis starts. Later lessons will turn that contract into folder structure, validation checks, and report language.

## ⚠️ Common Mistakes

- Starting with a tool choice instead of a decision.
- Choosing a question that requires names, emails, comments, or row-level private records.
- Treating correlation as proof that one event caused another.
- Making the project so broad that no result feels complete.
- Publishing charts without saying what data was excluded.

## 💡 Reminder

Before opening pandas, write the decision and the publication boundary in plain English.

## 🧼 Clean-Code Lens

- Represent the project question as structured data, not loose notes.
- Validate required fields before analysis work begins.
- Name limitations early so report text does not overclaim later.
- Keep private-data checks close to project planning, not only at export time.

## 🧪 Practice Tasks

1. Write a portfolio question for a sales, support, or learning platform dataset.
2. Add a `secondary_metric` field to the dataclass.
3. Add a validation rule that rejects questions with more than two target audiences.
4. Rewrite a vague question into a decision-ready question.
5. List three fields that should never appear in a public portfolio dataset.

## ✅ Knowledge Check

1. Why should a portfolio question name an audience?
2. What is the difference between a decision and a curiosity question?
3. Why should private-data terms be rejected during planning?
4. What does a limitation protect against?
5. Why is synthetic data useful for a public portfolio capstone?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: audience, decision, metric, boundary, limitation
  WATCH: analysis can be polished and still unsafe if the question requires private data
END

PRACTICE
BEGIN
  DEFINE: audience, action, metric, excluded fields
  REJECT: vague scope, personal identifiers, causal claims without design
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: text sequence type](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [pandas user guide: Intro to data structures](https://pandas.pydata.org/pandas-docs/stable/user_guide/dsintro.html)

## 🧭 Takeaways

- Portfolio analysis starts with a decision-ready question.
- Publication safety belongs in the project scope, not only in the final export.
- A strong question keeps later code, evidence, and report text focused.
