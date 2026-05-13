# Samples, Populations, And Bias

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a population and a sample.
- Identify common sources of sampling bias.
- Check whether groups in a sample are large enough to discuss.
- Write careful caveats for survey and product data.
- Protect private user-level data while reporting aggregate patterns.

## 🧠 Layman Explanation

A population is the full group you want to understand. A sample is the smaller group you actually observed. If you want to understand all customers but only survey people who opened last week's email, your sample may not represent all customers.

Bias means the data leans in a direction because of how it was collected, filtered, or measured. Bias does not always mean someone acted dishonestly. It often means the collection process missed part of the truth.

> Key mental model: a sample is a window, not the whole building.

## 🌍 Why This Matters

Real companies rarely observe everything perfectly. Survey responses can overrepresent happy customers. Product analytics can miss users who blocked tracking. Sales datasets can exclude refunds. Support tickets can overrepresent frustrated users.

Professional analysts state who is represented, who may be missing, and how that affects the conclusion.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Example |
|---|---|---|
| Population | Everyone or everything you want to discuss | All active customers |
| Sample | The observed subset | Customers who answered a survey |
| Sampling frame | Who had a chance to be included | Email recipients with valid addresses |
| Selection bias | Some groups were more likely to appear | Only power users responded |
| Nonresponse bias | Missing responses are not random | Unhappy customers ignored the survey |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from collections import Counter


SURVEY_ROWS = [
    {"segment": "Starter", "satisfaction": 4, "completed_on_mobile": True},
    {"segment": "Starter", "satisfaction": 5, "completed_on_mobile": True},
    {"segment": "Starter", "satisfaction": 3, "completed_on_mobile": False},
    {"segment": "Pro", "satisfaction": 4, "completed_on_mobile": True},
    {"segment": "Pro", "satisfaction": 4, "completed_on_mobile": False},
    {"segment": "Enterprise", "satisfaction": 5, "completed_on_mobile": False},
]


@dataclass(frozen=True)
class SampleAudit:
    row_count: int
    segment_counts: dict[str, int]
    small_segments: tuple[str, ...]
    mobile_share: float
    caveats: tuple[str, ...]


def audit_sample(rows: list[dict[str, object]], minimum_segment_size: int = 3) -> SampleAudit:
    if not rows:
        raise ValueError("Sample audit requires at least one row.")

    segments: list[str] = []
    mobile_count = 0
    for row in rows:
        segment = str(row["segment"]).strip()
        if not segment:
            raise ValueError("Segment cannot be blank.")
        score = int(row["satisfaction"])
        if score < 1 or score > 5:
            raise ValueError("Satisfaction must be between 1 and 5.")
        segments.append(segment)
        if bool(row["completed_on_mobile"]):
            mobile_count += 1

    counts = Counter(segments)
    small = tuple(sorted(segment for segment, count in counts.items() if count < minimum_segment_size))
    caveats = []
    if small:
        caveats.append("Some segments are too small for confident comparison.")
    if mobile_count == 0 or mobile_count == len(rows):
        caveats.append("Survey device mix is one-sided; collection channel may affect results.")
    caveats.append("Survey respondents may not represent all customers.")

    return SampleAudit(
        row_count=len(rows),
        segment_counts=dict(sorted(counts.items())),
        small_segments=small,
        mobile_share=round(mobile_count / len(rows), 3),
        caveats=tuple(caveats),
    )


if __name__ == "__main__":
    audit = audit_sample(SURVEY_ROWS)
    print(audit)
```

This audit does not publish names, emails, free-text comments, or user IDs. It reports sample structure so the analyst can describe limitations before making claims.

## 🧾 Bias Review Checklist

| Review Question | Why It Matters |
|---|---|
| Who could enter the dataset? | Defines the sampling frame |
| Who is missing? | Reveals blind spots |
| Are small groups being compared? | Prevents fragile segment claims |
| Was data self-reported? | Adds measurement uncertainty |
| Could private fields identify people? | Protects safe reporting |

## ⚠️ Common Mistakes

- Saying "customers think" when only survey respondents were measured.
- Comparing tiny segments as if they were stable.
- Ignoring collection channel, time period, or missing groups.
- Treating product telemetry as complete truth.
- Publishing small-group details that could expose individuals.

## 💡 Reminder

Always name the observed group before discussing the larger group.

## 🧼 Clean-Code Lens

- Validate score ranges and required categories.
- Keep row-level private data out of public summaries.
- Add minimum group-size thresholds before segment comparison.
- Return caveats with the audit, not as a separate afterthought.
- Use deterministic checks instead of random sampling in beginner examples.

## 🧪 Practice Tasks

1. Add a `response_rate` field if you know how many invitations were sent.
2. Add a warning when one segment is more than 70% of the sample.
3. Add a check for missing satisfaction values.
4. Convert `segment_counts` into a sorted Markdown table.
5. Write a caveat for a survey collected only from mobile users.

## ✅ Knowledge Check

1. What is the difference between a population and a sample?
2. Why can a survey sample be biased even when every response is honest?
3. Why are tiny segments risky to compare?
4. What private fields should stay out of public sample summaries?
5. Why should caveats be attached to the audit result?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: target group, observed group, collection process, small n, privacy
  WATCH: "all customers" wording
END

PRACTICE
BEGIN
  ADD: invitations, dominance warning, missing checks, table output, channel caveat
END
```

## 🔗 Resources

- [Python 3.14 `collections` documentation](https://docs.python.org/3.14/library/collections.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [pandas `DataFrame.groupby` documentation](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.groupby.html)

## 🧭 Takeaways

- A sample is the observed subset, not automatically the full truth.
- Bias often comes from collection and filtering, not bad intent.
- Public reports should describe representation limits and protect private rows.
