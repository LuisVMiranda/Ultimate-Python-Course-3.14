# Dashboard Signals, Thresholds, and No-Advice Framing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Add neutral review signals to a monthly finance dashboard.
- Explain the difference between a threshold and a recommendation.
- Keep dashboard messages educational and non-advisory.
- Write small functions that turn metrics into review prompts.

## 🧠 Layman Explanation

A dashboard signal is like a sticky note on a report: "Look here." It should not say, "Do this with your money." A threshold is simply the line where the program decides to show the sticky note.

> Key mental model: a financial dashboard can point to patterns, but it should not decide what the user should do.

This matters because financial dashboards can be misread as advice. In this course, signals are review prompts based on fictional data.

## 🌍 Why This Matters

Fintech reporting often uses labels such as "high", "low", "risk", or "attention needed." Those labels can be useful, but they can also overstate what the data proves.

| Signal Type | Good Framing | Risky Framing |
|---|---|---|
| Expense share | "Expenses are above the selected review threshold." | "You are spending too much." |
| Net flow | "Net flow is negative for this period." | "You must reduce expenses." |
| Category concentration | "One category is a large share of expenses." | "This category is bad." |
| Missing data | "No records were included." | "The account had no activity." |

The professional habit is to describe what the tool measured and what limit triggered the message.

## 📚 Concept Walkthrough

| Term | Meaning | Example |
|---|---|---|
| Threshold | A configured comparison value | Expense ratio greater than 80 percent |
| Signal | A message produced by a threshold | `review_expense_ratio` |
| Severity | Scan-friendly level | `info`, `review`, `warning` |
| No-advice framing | Neutral wording | "review" instead of "change behavior" |

Signals should include reason codes. Reason codes make tests and reviews easier because the output is not just prose.

## 💻 Code Example

This example adds review signals to a report dictionary.

```python
from __future__ import annotations

from decimal import Decimal, InvalidOperation


def decimal_from_report(report: dict[str, object], key: str) -> Decimal:
    try:
        return Decimal(str(report[key]))
    except (KeyError, InvalidOperation) as exc:
        raise ValueError(f"Report field {key!r} must be a decimal string.") from exc


def build_dashboard_signals(report: dict[str, object]) -> list[dict[str, str]]:
    income = decimal_from_report(report, "income")
    expenses = decimal_from_report(report, "expenses")
    net_flow = decimal_from_report(report, "net_flow")
    signals: list[dict[str, str]] = []

    if income == 0 and expenses > 0:
        signals.append({
            "code": "expense_without_income",
            "severity": "review",
            "message": "Expenses exist for this period, but no income records were included.",
        })
    elif income > 0:
        expense_ratio = expenses / income
        if expense_ratio >= Decimal("0.80"):
            signals.append({
                "code": "expense_ratio_review",
                "severity": "review",
                "message": "Expenses are at or above the selected 80 percent review threshold.",
            })

    if net_flow < 0:
        signals.append({
            "code": "negative_net_flow",
            "severity": "review",
            "message": "Net flow is negative for this report period.",
        })

    if not signals:
        signals.append({
            "code": "no_review_signal",
            "severity": "info",
            "message": "No configured review thresholds were triggered.",
        })

    return signals


sample_report = {
    "income": "3000.00",
    "expenses": "2550.00",
    "net_flow": "450.00",
}

for signal in build_dashboard_signals(sample_report):
    print(f"{signal['severity']}: {signal['code']} - {signal['message']}")
```

Notice the wording. The signal says a configured threshold was triggered. It does not tell the learner what to do with money.

## ⚠️ Common Mistakes

- Writing dashboard messages that sound like financial advice.
- Hiding the threshold that produced a signal.
- Using vague codes such as `bad` or `danger` instead of review-specific names.
- Treating missing records as proof of no activity.
- Creating too many signals, which makes the dashboard harder to scan.

## 💡 Reminder

Dashboard signals should be explainable, neutral, and tied to a measured condition.

## 🧼 Clean-Code Lens

- Put threshold logic in small functions.
- Use reason codes that tests can assert.
- Keep signal messages factual and non-accusatory.
- Avoid hard-to-test formatting inside calculation functions.
- Make configured thresholds visible in code or report metadata.

## 🧪 Practice Tasks

1. Add a signal when `record_count` is zero.
2. Add a category concentration signal when one category is more than 60 percent of expenses.
3. Add a `thresholds` dictionary so the 80 percent value is configurable.
4. Write a test case for a report with no triggered review signals.

## ✅ Knowledge Check

1. What is the difference between a threshold and a recommendation?
2. Why should a signal include a reason code?
3. Why is "Expenses crossed the review threshold" safer than "You spent too much"?
4. What should a dashboard say when records are missing?
5. Why should signal logic be separate from rendering?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: measured rule versus personal instruction
  CONSIDER: reason code supports tests and review
  WATCH: missing data is not proof of no activity
  SEPARATE: signal calculation from display formatting
END

PRACTICE
BEGIN
  CHECK: record_count == 0
  COMPUTE: category_total / expenses
  CONFIGURE: threshold constants or dictionary
  ASSERT: no_review_signal for ordinary case
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: decimal](https://docs.python.org/3.14/library/decimal.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Consumer Financial Protection Bureau: Ask CFPB](https://www.consumerfinance.gov/ask-cfpb/)

## 🧭 Takeaways

- Dashboard signals are review prompts, not financial advice.
- Thresholds need clear reason codes and neutral wording.
- Missing or limited data should be described honestly.
