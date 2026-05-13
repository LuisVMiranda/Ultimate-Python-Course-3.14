# Data Collection, Privacy, And Documentation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why dataset origin matters.
- Create a small data card for an ML dataset.
- Identify personally identifiable information and sensitive operational data.
- Apply data minimization to beginner AI projects.
- Document assumptions before modeling.

## 🧠 Layman Explanation

Data is not just "stuff in a file." It came from somewhere, was collected for a reason, and may contain information about real people or real businesses. If you do not know where the data came from, you do not know what the model is really learning.

> Key mental model: every dataset has a backstory, and undocumented backstories become hidden bugs.

A data card is a short document that explains that backstory. It does not need to be fancy. It should answer where the data came from, what each column means, what is sensitive, what is missing, and what the dataset should not be used for.

## 🌍 Why This Matters

In professional AI work, privacy and documentation are not optional polish. They affect:

- Legal and compliance review.
- Customer trust.
- Security boundaries.
- Model evaluation.
- Debugging when predictions look strange.
- Whether a portfolio project can be shared publicly.

Even when you use synthetic or public data, you should practice documenting source, purpose, and limitations.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Data source | Where the data came from | Export from support system |
| Data purpose | Why it was collected | Resolve customer tickets |
| Data minimization | Keep only what the task needs | Use plan type, not full billing address |
| PII | Data that can identify a person | Email address, phone number |
| Sensitive attribute | Data that can cause unfair treatment or harm | Health, precise location, protected class |
| Data card | Plain-language dataset documentation | Portfolio-ready quality report section |

## 💻 Code Example

This example scans a schema for risky column names. It is not a complete privacy system, but it teaches a useful review habit: look for sensitive fields before using them.

```python
from dataclasses import dataclass


SENSITIVE_NAME_HINTS = {
    "email",
    "phone",
    "password",
    "token",
    "address",
    "ssn",
    "birthdate",
    "health",
    "salary",
}


@dataclass(frozen=True)
class ColumnReview:
    name: str
    is_sensitive: bool
    reason: str


def review_columns_for_privacy(columns: list[str]) -> list[ColumnReview]:
    reviews: list[ColumnReview] = []

    for column in columns:
        normalized = column.lower()
        matches = sorted(hint for hint in SENSITIVE_NAME_HINTS if hint in normalized)
        if matches:
            reviews.append(
                ColumnReview(
                    name=column,
                    is_sensitive=True,
                    reason=f"Name contains sensitive hint: {', '.join(matches)}",
                )
            )
        else:
            reviews.append(
                ColumnReview(
                    name=column,
                    is_sensitive=False,
                    reason="No obvious sensitive name hint found.",
                )
            )

    return reviews


for review in review_columns_for_privacy(["ticket_id", "customer_email", "plan", "message"]):
    print(review)
```

The output is evidence for review, not permission to use the data. A column can still be sensitive even if its name looks harmless.

## 📝 Data Card Template

| Section | Question To Answer | Example |
|---|---|---|
| Source | Where did the dataset come from? | Synthetic support tickets created for practice |
| Purpose | Why was it collected? | Teach dataset inspection |
| Rows and columns | What is the shape? | 500 rows, 8 columns |
| Label | What is the target? | Reviewed ticket priority |
| Sensitive fields | What needs protection? | Message text may contain private details |
| Known gaps | What is missing or weak? | No real review history |
| Not for | What should it not be used for? | Production triage decisions |

## ⚠️ Common Mistakes

- Copying public datasets without checking license, consent, or terms.
- Keeping names, emails, tokens, or addresses when they are not needed.
- Assuming synthetic data has no bias or unrealistic pattern.
- Publishing raw sample rows that contain private text.
- Documenting only the model and not the data.

## 💡 Reminder

If you would be uncomfortable explaining a column to a user whose data appears there, pause before using it.

## 🧼 Clean-Code Lens

- Store privacy review logic separately from model logic.
- Treat data cards as part of the project, not as afterthoughts.
- Use allowlists for columns that are approved for modeling.
- Redact or aggregate sensitive examples in reports.
- Keep local files out of public repos when they contain private data.

## 🧪 Practice Tasks

1. Write a data card for a synthetic support-ticket dataset.
2. List five column names and mark which ones need privacy review.
3. Choose one sensitive column and propose a safer replacement.
4. Explain one dataset use that should be forbidden.
5. Add a "known limitations" section to your data card.

## ✅ Knowledge Check

1. Why does dataset source matter for ML work?
2. What is data minimization?
3. Why is a column-name scan not enough to prove a dataset is safe?
4. What belongs in a data card?
5. Why should portfolio projects avoid publishing raw private rows?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: source, purpose, label, sensitive fields, limitations
END

TASK 2
BEGIN
  CONSIDER: direct identifiers, indirect identifiers, secret-like fields
END

TASK 3
BEGIN
  CONSIDER: remove, hash only if justified, aggregate, category instead of raw value
END

TASK 4
BEGIN
  CONSIDER: production decisions, high-stakes use, unsupported population
END

TASK 5
BEGIN
  CONSIDER: missing context, small size, synthetic patterns, label uncertainty
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [Google Machine Learning Crash Course: Data](https://developers.google.com/machine-learning/crash-course/data-numerical)

## 🧭 Takeaways

- Dataset origin and purpose shape what a model can responsibly learn.
- Privacy review starts before training.
- Data cards make assumptions visible.
- Minimizing sensitive data is a professional habit, not a limitation.

