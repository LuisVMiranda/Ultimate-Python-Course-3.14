# Writing Executive Summaries From Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Convert aggregate metrics into a concise executive summary.
- Lead with the decision-relevant message instead of process details.
- Format a small Markdown summary from checked data.
- Keep recommendation language practical and traceable.
- Explain why generated prose still needs human review.

## 🧠 Layman Explanation

An executive summary is like the label on a medicine bottle. It does not include every chemistry detail, but it must tell the reader what the medicine is for, how serious the situation is, and what to do safely.

For analysis, the summary should answer: what happened, why it matters, what should happen next, and how confident the team should be.

> Key mental model: an executive summary is the front door to the analysis, not a compressed notebook.

## 🌍 Why This Matters

Busy stakeholders may only read the first page. If the summary is vague, they miss the decision. If it is dramatic, they may overreact. If it hides limits, they may trust the wrong number.

Good summaries are short, but they are not shallow. They carry checked metrics, source context, uncertainty, and action.

## 📚 Concept Walkthrough

| Summary Element | Purpose | Good Question |
|---|---|---|
| Headline | Names the main finding | What should the reader remember? |
| Metric | Anchors the claim | Which checked number supports it? |
| Meaning | Translates number into decision context | Why does this matter now? |
| Recommendation | Suggests action | What should be done next? |
| Review note | Explains uncertainty | What should be checked before scaling action? |

Executive summaries usually work best with plain verbs: increased, decreased, exceeded, missed, held steady, needs review, or needs monitoring.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BriefMetric:
    name: str
    current: float
    previous: float
    unit: str
    decision_threshold: float


def percent_change(current: float, previous: float) -> float:
    if previous == 0:
        raise ValueError("Cannot calculate percent change from a zero baseline.")
    return (current - previous) / previous


def write_summary(metric: BriefMetric) -> str:
    change = percent_change(metric.current, metric.previous)
    direction = "increased" if change > 0 else "decreased" if change < 0 else "held steady"
    needs_action = abs(change) >= metric.decision_threshold
    status = "needs review" if needs_action else "should be monitored"
    return (
        f"{metric.name} {direction} by {abs(change):.1%} "
        f"from {metric.previous:.1f}{metric.unit} to {metric.current:.1f}{metric.unit}. "
        f"The movement {status} because the decision threshold is {metric.decision_threshold:.0%}. "
        "Review segment-level evidence before changing policy."
    )


metric = BriefMetric(
    name="Median support reply time",
    current=5.8,
    previous=4.0,
    unit=" hours",
    decision_threshold=0.20,
)

print(write_summary(metric))
```

The function does not try to sound fancy. It makes the calculation visible and keeps the recommendation tied to a threshold.

## ⚠️ Common Mistakes

- Starting with "I loaded the CSV" instead of the decision-relevant finding.
- Reporting a percentage change without the original values.
- Using emotional words like "terrible" or "amazing" instead of evidence.
- Recommending a permanent policy change from one short period.
- Letting generated prose skip human review.

## 💡 Reminder

A strong executive summary should be short enough to scan and specific enough to audit.

## 🧼 Clean-Code Lens

- Keep numeric calculation separate from sentence formatting.
- Validate impossible baselines before writing prose.
- Name thresholds so recommendation logic is visible.
- Use deterministic text generation for testable output.
- Review generated summaries for tone, missing context, and overclaiming.

## 🧪 Practice Tasks

1. Change the metric to signup conversion and write a new summary.
2. Add a `segment` field and include it in the sentence.
3. Add a check that rejects negative time values.
4. Write a test case for a metric that held steady.
5. Rewrite the output in simpler language for a non-technical manager.

## ✅ Knowledge Check

1. Why should a summary include both current and previous values?
2. What is the risk of starting with analysis process details?
3. Why does the code reject a zero baseline?
4. What makes a recommendation traceable?
5. Why does generated prose still require review?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: baseline, decision threshold, concise headline, review path
  WATCH: percent change without raw values can mislead
END

PRACTICE
BEGIN
  MODIFY: metric fields, validation, tests, audience language
  CHECK: summary still has finding, evidence, action, boundary
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [pandas user guide: Essential basic functionality](https://pandas.pydata.org/pandas-docs/stable/user_guide/basics.html)

## 🧭 Takeaways

- Executive summaries lead with checked meaning, not notebook steps.
- Good generated prose keeps calculations and thresholds visible.
- Concise communication still needs evidence, context, and human review.
