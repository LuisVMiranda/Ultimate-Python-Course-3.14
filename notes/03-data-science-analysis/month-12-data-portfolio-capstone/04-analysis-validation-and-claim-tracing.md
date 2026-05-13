# Analysis Validation And Claim Tracing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Aggregate prepared account data into segment-level metrics.
- Validate whether there is enough evidence to publish a segment claim.
- Trace every written claim back to a metric.
- Write limitations beside recommendations.
- Avoid confusing ranking with proof of cause.

## 🧠 Layman Explanation

A claim is a sentence that asks someone to believe something. In data work, every claim should have a receipt. That receipt is the metric, table, or check that supports the sentence.

If your report says "Enterprise accounts need review," the reader should be able to ask, "Based on what?" and find the evidence quickly.

> Key mental model: claims without traceable evidence are opinions wearing a chart costume.

## 🌍 Why This Matters

A professional analyst may influence staffing, marketing, pricing, or customer outreach. Weak claims can waste money or harm users. Strong claims are specific, traceable, limited, and reviewable.

This lesson turns prepared account rows into segment-level evidence. It also suppresses tiny segments because small groups can be unstable and may accidentally expose details even when names are absent.

## 📚 Concept Walkthrough

| Report Element | Good Version | Weak Version |
|---|---|---|
| Claim | "Enterprise has the highest average risk score." | "Enterprise is bad." |
| Evidence | Metric value, sample size, and comparison | A vague chart impression |
| Limitation | "Synthetic data, not causal proof." | No limitation |
| Recommendation | "Review outreach priority." | "Change the whole strategy." |
| Trace | Claim ID linked to metrics | Text disconnected from data |

Claim tracing does not make the result automatically correct. It makes the result inspectable.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd


MIN_ACCOUNTS_PER_SEGMENT = 2


@dataclass(frozen=True)
class Claim:
    claim_id: str
    statement: str
    evidence_metric: str
    evidence_value: float
    limitation: str
    next_action: str


def segment_metrics(prepared: pd.DataFrame) -> pd.DataFrame:
    summary = (
        prepared.groupby("segment", as_index=False)
        .agg(
            accounts=("account_id", "nunique"),
            average_risk=("retention_risk_score", "mean"),
            renewal_rate=("renewed", "mean"),
            monthly_revenue=("monthly_revenue", "sum"),
        )
        .sort_values(["average_risk", "monthly_revenue"], ascending=False)
    )
    return summary.loc[summary["accounts"] >= MIN_ACCOUNTS_PER_SEGMENT].copy()


def build_priority_claim(summary: pd.DataFrame) -> Claim:
    if summary.empty:
        raise ValueError("No segment has enough records for a publishable claim.")

    top = summary.iloc[0]
    segment = str(top["segment"])
    average_risk = float(top["average_risk"])
    renewal_rate = float(top["renewal_rate"])

    return Claim(
        claim_id="retention-priority-segment",
        statement=f"{segment} should be reviewed first for retention outreach.",
        evidence_metric="average_risk",
        evidence_value=round(average_risk, 2),
        limitation="This ranking uses synthetic observational data and does not prove what caused the risk.",
        next_action=f"Review {segment} onboarding and support history before changing outreach policy.",
    )


prepared = pd.DataFrame(
    [
        {"account_id": "A-100", "segment": "Enterprise", "monthly_revenue": 1400, "renewed": True, "retention_risk_score": 43.0},
        {"account_id": "A-101", "segment": "Enterprise", "monthly_revenue": 1800, "renewed": False, "retention_risk_score": 72.5},
        {"account_id": "A-102", "segment": "Startup", "monthly_revenue": 300, "renewed": True, "retention_risk_score": 12.0},
        {"account_id": "A-103", "segment": "Startup", "monthly_revenue": 500, "renewed": True, "retention_risk_score": 18.0},
    ]
)

summary = segment_metrics(prepared)
claim = build_priority_claim(summary)
print(summary)
print(asdict(claim))
```

The claim stores the metric name and value directly. In the capstone, that structure will be saved into a JSON manifest so the report can be audited after publication.

## ⚠️ Common Mistakes

- Ranking segments without checking sample size.
- Writing recommendations that are stronger than the evidence.
- Saying a metric "caused" an outcome when the project only observes patterns.
- Forgetting to save the metric values behind report sentences.
- Treating a single top segment as the only story in the data.

## 💡 Reminder

A portfolio claim should pass this test: "Can I point to the exact evidence that produced this sentence?"

## 🧼 Clean-Code Lens

- Use a `Claim` structure instead of loose report strings.
- Keep aggregation separate from claim writing.
- Store evidence metric names with values.
- Suppress groups that are too small to publish responsibly.
- Include a next action that asks for review, not blind automation.

## 🧪 Practice Tasks

1. Add a second claim for the lowest renewal rate.
2. Add a `comparison_value` field to the `Claim` dataclass.
3. Reject claims when the top two segment scores are nearly tied.
4. Write a limitation for missing customer tenure data.
5. Explain why a claim ID is useful in a JSON manifest.

## ✅ Knowledge Check

1. What makes a data claim traceable?
2. Why does the example suppress tiny segments?
3. Why is ranking not the same as proving cause?
4. What belongs in a limitation?
5. Why should the next action ask for review before policy change?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: claim id, metric name, metric value, sample size, limitation
  WATCH: observational ranking supports review, not causal certainty
END

PRACTICE
BEGIN
  EXTEND: second claim, comparison value, tied-score guard, missing-data limitation
  TRACE: every sentence back to a stored metric
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pandas user guide: Group by split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)
- [pandas API reference: DataFrame.to_markdown](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.to_markdown.html)

## 🧭 Takeaways

- Claims need evidence, limitations, and next actions.
- Small groups can be both unstable and privacy-sensitive.
- Traceable claims make portfolio reports easier to review and defend.
