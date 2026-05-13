# Data Quality, Privacy, And Analysis Limits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain data quality in practical terms.
- Identify common privacy-sensitive columns.
- Write simple quality checks for columns and rows.
- State limitations without weakening the report.
- Avoid misleading claims from small or messy datasets.

## 🧠 Layman Explanation

Data quality means the data is fit for the question you are asking. A dataset can be valid for one question and weak for another. A sales CSV may be useful for counting orders by region, but useless for measuring customer satisfaction if it has no satisfaction column.

> Key mental model: good analysis is not only about what the data says; it is also about what the data cannot say.

Privacy is part of quality because unsafe handling can harm people and organizations. A report should not expose names, emails, phone numbers, account IDs, or sensitive notes unless there is a clear, approved reason.

## 🌍 Why This Matters

Professional analysts are trusted because they document caveats. They tell managers when a chart is based on incomplete data, when a metric changed definition, when a sample is too small, or when a report must hide private fields.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Completeness | Required values are present | Missing amount count |
| Consistency | Values follow the same format | `North` vs `north` |
| Validity | Values fit allowed rules | Amount is not text |
| Uniqueness | IDs do not repeat unexpectedly | Duplicate sale IDs |
| Privacy review | Check whether data can identify people | Email and phone columns |
| Limitation | What the report cannot prove | "This does not explain cause" |

## 💻 Code Example

```python
SENSITIVE_NAME_PARTS = ("name", "email", "phone", "address", "ssn", "token")


def find_sensitive_headers(headers: list[str]) -> list[str]:
    flagged = []

    for header in headers:
        normalized = header.lower().replace("-", "_")
        if any(part in normalized for part in SENSITIVE_NAME_PARTS):
            flagged.append(header)

    return flagged


def find_duplicate_ids(rows: list[dict[str, str]], id_column: str) -> list[str]:
    seen = set()
    duplicates = []

    for row in rows:
        value = row.get(id_column, "").strip()
        if not value:
            continue
        if value in seen:
            duplicates.append(value)
        else:
            seen.add(value)

    return duplicates


headers = ["sale_id", "customer_email", "region", "amount"]
rows = [
    {"sale_id": "S001"},
    {"sale_id": "S002"},
    {"sale_id": "S001"},
]

print(find_sensitive_headers(headers))
print(find_duplicate_ids(rows, "sale_id"))
```

This code flags likely privacy-sensitive headers by name. It is a starting check, not a legal or compliance decision.

## 🧯 Limitation Statements

| Weak Claim | Stronger Professional Claim |
|---|---|
| "North performs best." | "North has the highest total in this file; missing rows and sales mix were not evaluated." |
| "Customers prefer Product A." | "Product A appears most often in this sample; preference was not directly measured." |
| "The data is clean." | "The checked columns passed these specific validation rules." |
| "The average is 42." | "The mean of 87 valid values is 42; 13 rows had missing amounts." |

## ⚠️ Common Mistakes

- Saying "clean data" without listing the checks performed.
- Publishing raw identifiers in report examples.
- Assuming a small sample represents all users.
- Treating duplicates as always wrong without understanding the row meaning.
- Turning caveats into vague apologies instead of precise limitations.

## 💡 Reminder

A limitation is not a failure. It is a boundary that keeps the report honest.

## 🧼 Clean-Code Lens

- Store quality rules in named functions.
- Make privacy checks visible in the report.
- Report counts of problems, not raw private values.
- Keep limitation text specific to the dataset and question.
- Avoid building conclusions into validation functions.

## 🧪 Practice Tasks

1. Add `date_of_birth` and `api_token` to the sensitive-header examples and predict the output.
2. Write a check that counts blank IDs.
3. Write a limitation statement for a dataset with only one week of sales.
4. Explain when duplicate IDs might be valid.
5. Change the duplicate check so it returns counts instead of raw duplicated values.

## ✅ Knowledge Check

1. What does "fit for the question" mean?
2. Why is privacy part of data quality?
3. Why is a sensitive-header check only a starting point?
4. What is the difference between a validation result and a conclusion?
5. Why should reports avoid raw private identifiers?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: birth may need added keyword, token already flagged
END

TASK 2
BEGIN
  CONSIDER: missing id, strip, count, no raw private values
END

TASK 3
BEGIN
  CONSIDER: time window, seasonality, limited evidence
END

TASK 4
BEGIN
  CONSIDER: one customer many orders, one order many items
END

TASK 5
BEGIN
  CONSIDER: Counter, duplicate count, safer aggregate report
END
```

## 🔗 Resources

- [Python 3.14 Set Types documentation](https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset)
- [Python 3.14 `collections.Counter` documentation](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)

## 🧭 Takeaways

- Data quality depends on the question.
- Privacy checks belong in beginner analysis workflows.
- Validation reports should state exactly what was checked.
- Honest limitations make analysis more trustworthy.
