# Privacy, Accessibility, And Publication Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Classify dashboard fields as public, internal, or private.
- Suppress small segments that could reveal individual behavior.
- Add accessibility-minded text to dashboard artifacts.
- Explain why dashboards need publication rules.
- Review dashboard output before sharing it outside the team.

## 🧠 Layman Explanation

Publishing a dashboard is like putting a notice on a wall. Even if the numbers are correct, the wrong detail in the wrong place can embarrass a customer, expose a teammate, or mislead a decision maker. The safe version shows useful aggregate signals and hides details that do not belong in public output.

> Key mental model: a dashboard is only ready when the audience, numbers, and exposure level match.

## 🌍 Why This Matters

Dashboards often travel farther than expected. A file made for one manager may be forwarded, screenshotted, or copied into a presentation. Professional analysts protect people by designing publication boundaries before output exists: no raw names, no emails, no tiny groups, clear labels, accessible tables, and honest caveats.

Accessibility also matters. A dashboard that relies only on color or unlabeled charts excludes readers and increases interpretation risk.

## 📚 Concept Walkthrough

| Boundary | Good Habit | Risk Avoided |
|---|---|---|
| Private fields | Keep names, emails, and comments out of output | Personal data exposure |
| Small segments | Suppress groups below a minimum count | Re-identification |
| Color | Pair color with text status | Color-only meaning |
| Labels | Use plain metric names and notes | Misinterpretation |
| Caveats | Document freshness and exclusions | Overconfidence |

Publication rules should be code, not only a checklist. The code below suppresses small groups before rendering a table.

## 💻 Code Example

```python
from __future__ import annotations

from html import escape

import pandas as pd


PRIVATE_COLUMN_HINTS = ("name", "email", "phone", "comment")
MIN_PUBLIC_GROUP_SIZE = 3


def detect_private_columns(columns: list[str]) -> list[str]:
    return [
        column
        for column in columns
        if any(hint in column.lower() for hint in PRIVATE_COLUMN_HINTS)
    ]


def build_public_team_summary(tickets: pd.DataFrame) -> pd.DataFrame:
    private_columns = detect_private_columns(list(tickets.columns))
    if private_columns:
        raise ValueError(f"Private columns are not allowed in public dashboard output: {private_columns}")

    summary = (
        tickets.groupby("team", as_index=False)
        .agg(ticket_count=("ticket_id", "count"), average_reply_hours=("reply_hours", "mean"))
        .sort_values("ticket_count", ascending=False)
    )
    public = summary.loc[summary["ticket_count"] >= MIN_PUBLIC_GROUP_SIZE].copy()
    public["average_reply_hours"] = public["average_reply_hours"].round(1)
    return public


def render_accessible_table(summary: pd.DataFrame) -> str:
    caption = "Team-level support summary. Small teams are suppressed for privacy."
    table = summary.to_html(index=False, escape=True, classes="summary-table")
    return f"<p>{escape(caption)}</p>\n{table}"


sample = pd.DataFrame(
    [
        {"ticket_id": "T-1", "team": "Billing", "reply_hours": 2.0},
        {"ticket_id": "T-2", "team": "Billing", "reply_hours": 3.0},
        {"ticket_id": "T-3", "team": "Billing", "reply_hours": 4.0},
        {"ticket_id": "T-4", "team": "VIP", "reply_hours": 1.0},
    ]
)

print(render_accessible_table(build_public_team_summary(sample)))
```

The `VIP` group is useful internally, but too small for a public summary. Suppression protects the people behind the rows.

## ⚠️ Common Mistakes

- Treating dashboard output as safe because it contains aggregates.
- Letting small segment rows identify a person or customer.
- Using only red, yellow, and green colors to communicate status.
- Publishing private-looking columns by accident.
- Omitting caveats because they make the dashboard look less polished.

## 💡 Reminder

Privacy and accessibility are dashboard quality requirements, not optional finishing touches.

## 🧼 Clean-Code Lens

- Encode private-column detection in a reusable function.
- Keep minimum group size as a named constant.
- Use captions and text status alongside visual styling.
- Raise errors for private fields in public dashboards.
- Document suppression rules in the dashboard itself.

## 🧪 Practice Tasks

1. Add `address` to the private-column hints.
2. Add a suppression note that reports how many groups were hidden.
3. Add a text status beside every metric card.
4. Write a test that `customer_email` causes a `ValueError`.
5. Draft a publication checklist for an internal dashboard.

## ✅ Knowledge Check

1. Why can aggregates still create privacy risk?
2. What problem does small-segment suppression reduce?
3. Why should color never be the only status signal?
4. Why should private-column checks run before rendering?
5. What should a caveat tell a dashboard reader?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: re-identification, minimum group count, text labels, pre-render checks, freshness and exclusions
  WATCH: dashboards can be forwarded beyond the first audience
END

PRACTICE
BEGIN
  ADD: private hint, suppression count, text status, private-column test
  WRITE: publication checklist
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: html](https://docs.python.org/3.14/library/html.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas user guide: Group by split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)
- [W3C Web Accessibility Initiative: Tables concepts](https://www.w3.org/WAI/tutorials/tables/)

## 🧭 Takeaways

- Publication boundaries decide what a dashboard is allowed to show.
- Small groups, private fields, and color-only meaning are dashboard risks.
- Safe dashboards explain suppression, freshness, and status in text.
