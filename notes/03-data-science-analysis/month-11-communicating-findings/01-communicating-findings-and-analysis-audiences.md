# Communicating Findings And Analysis Audiences

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why data work is incomplete until it supports a decision.
- Identify the audience, decision, and action behind an analysis brief.
- Separate analyst notes from executive communication.
- Build a small audience plan from aggregate metrics.
- Describe privacy and trust risks in published findings.

## 🧠 Layman Explanation

An analysis brief is like a weather report for a decision-maker. The meteorologist does not hand the mayor every thermometer reading. They explain the expected storm, the confidence level, who may be affected, and what action should happen before the weather changes.

Data communication works the same way. A useful brief does not show everything you calculated. It explains the few checked findings that help someone choose a responsible next step.

> Key mental model: analysis communication is not "showing data"; it is helping a specific person make a safer decision.

## 🌍 Why This Matters

In real analyst, BI, data operations, and junior data science roles, your work is judged by whether people can use it. A technically correct notebook can still fail if the reader cannot tell what happened, why it matters, what is uncertain, and what to do next.

This month builds on the previous Data Science and Analysis months. You already learned cleaning, joins, statistics, validation, dashboards, and reproducible artifacts. Now you learn how to turn those checked outputs into professional communication.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Audience | The person or team reading the brief | Defines vocabulary, detail, and risk level |
| Decision | The choice the reader must make | Controls what evidence belongs |
| Finding | A checked pattern in the data | Supports a claim, warning, or recommendation |
| Action | What the reader should do next | Converts insight into work |
| Boundary | What the data cannot prove | Protects trust and prevents overclaiming |

Analyst notes and executive briefs have different jobs.

| Artifact | Main Reader | Should Include |
|---|---|---|
| Analyst notebook | Analyst or reviewer | Detailed steps, checks, rejected ideas |
| Dashboard | Repeated decision-maker | Current metrics, status, drill-down hints |
| Executive brief | Busy stakeholder | Finding, evidence, recommendation, risk |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AudiencePlan:
    audience: str
    decision: str
    useful_detail: str
    avoid_detail: str
    action_format: str


def choose_audience_plan(role: str) -> AudiencePlan:
    normalized = role.strip().lower()
    plans = {
        "support director": AudiencePlan(
            audience="Support Director",
            decision="Where should we focus queue improvement this week?",
            useful_detail="aggregate backlog, reply time, satisfaction, risk segment",
            avoid_detail="individual ticket text, customer emails, raw agent rankings",
            action_format="one recommendation plus a follow-up check",
        ),
        "finance lead": AudiencePlan(
            audience="Finance Lead",
            decision="Which revenue risk needs investigation before month close?",
            useful_detail="aggregate revenue impact, confidence, affected channel",
            avoid_detail="customer names, full invoices, unsupported forecasts",
            action_format="risk statement plus evidence table",
        ),
    }
    if normalized not in plans:
        raise ValueError(f"No audience plan defined for {role!r}.")
    return plans[normalized]


plan = choose_audience_plan("support director")
print(plan.audience)
print(plan.decision)
print(f"Include: {plan.useful_detail}")
print(f"Avoid: {plan.avoid_detail}")
```

The code is small, but it models a serious habit: define the reader and decision before choosing details.

## ⚠️ Common Mistakes

- Writing for "everyone" and satisfying no one.
- Opening with methodology before the reader knows the decision.
- Including raw rows when aggregate evidence is enough.
- Treating charts as conclusions instead of evidence.
- Hiding uncertainty because it feels less impressive.

## 💡 Reminder

Before writing a brief, write one sentence: "This is for `audience`, who needs to decide `decision`."

## 🧼 Clean-Code Lens

- Represent audience plans with named fields, not loose dictionaries.
- Validate unknown roles instead of guessing the reader's needs.
- Keep private details out of communication artifacts by default.
- Separate planning data from final prose generation.
- Use aggregate wording unless row-level detail is explicitly approved.

## 🧪 Practice Tasks

1. Add an audience plan for a product manager.
2. Write a one-sentence decision statement for a dashboard you built earlier.
3. List three details that should stay in analyst notes, not the executive brief.
4. Explain why "monthly revenue increased" is not enough without audience and action.
5. Rewrite the support director plan for a non-technical reader.

## ✅ Knowledge Check

1. Why is a brief audience-specific?
2. What is the difference between a finding and a decision?
3. Why should raw customer rows usually stay out of executive communication?
4. What should happen when the audience role is unknown?
5. How does a decision statement reduce unnecessary detail?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: audience, decision, aggregate evidence, validation, privacy boundary
  WATCH: charts and raw rows are evidence, not automatic recommendations
END

PRACTICE
BEGIN
  DEFINE: reader, choice, useful detail, avoided detail
  REWRITE: plain language before technical terms
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas user guide: Essential basic functionality](https://pandas.pydata.org/pandas-docs/stable/user_guide/basics.html)
- [pandas user guide: Group by split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)

## 🧭 Takeaways

- Communication starts with audience and decision, not chart type.
- A professional brief includes what matters and excludes what creates risk.
- Private raw detail should stay out of publishable analysis unless there is a clear approval path.
