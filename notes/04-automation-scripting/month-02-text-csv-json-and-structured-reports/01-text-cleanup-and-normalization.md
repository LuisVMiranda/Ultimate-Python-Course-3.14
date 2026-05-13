# 01 - Text Cleanup and Normalization

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain text normalization in everyday language.
- Clean whitespace, casing, and labels without changing the original meaning.
- Choose conservative cleanup rules for business exports.
- Separate raw text from cleaned text.
- Test small text cleanup functions.

## 🧠 Layman Explanation

Text cleanup is like making a handwritten list readable before you file it. You are not rewriting the message. You are removing avoidable mess: extra spaces, inconsistent casing, and repeated labels that make later work harder.

In automation, text cleanup must be conservative. A script should not guess too much because guessing can damage data.

> Key mental model: normalize the shape of text, but do not invent meaning.

## 🌍 Why This Matters

Real workplace files often come from forms, spreadsheets, copy-paste workflows, exports, and old systems. One row might say `Active`, another says ` active `, and another says `ACTIVE`. Humans can see they probably mean the same status. A program needs a clear rule.

Text cleanup is used in support-ticket triage, CRM cleanup, report generation, QA evidence, finance reconciliation, and internal operations scripts.

## 📚 Concept Walkthrough

| Cleanup Rule | What It Does | Risk |
|---|---|---|
| `strip()` | Removes leading and trailing whitespace | Low risk |
| `" ".join(text.split())` | Collapses repeated internal whitespace | Medium risk for addresses or formatted notes |
| `casefold()` | Normalizes text for comparison | Good for matching, not always for display |
| Mapping table | Converts known labels to approved labels | Safe when unknown labels are reported |
| Blind replacement | Changes text based on broad guesses | Risky without review |

## 💻 Code Example

```python
from __future__ import annotations

import unittest


STATUS_LABELS = {
    "active": "active",
    "enabled": "active",
    "inactive": "inactive",
    "disabled": "inactive",
    "pending": "pending",
}


def compact_spaces(text: str) -> str:
    return " ".join(text.strip().split())


def normalize_name(raw_name: str) -> str:
    compacted = compact_spaces(raw_name)
    if not compacted:
        raise ValueError("Name is required.")
    return compacted.title()


def normalize_status(raw_status: str) -> str:
    key = compact_spaces(raw_status).casefold()
    if key not in STATUS_LABELS:
        raise ValueError(f"Unsupported status: {raw_status!r}")
    return STATUS_LABELS[key]


class TextCleanupTests(unittest.TestCase):
    def test_name_cleanup_keeps_words_readable(self) -> None:
        self.assertEqual("Ana Silva", normalize_name("  ana   silva "))

    def test_status_cleanup_uses_known_labels(self) -> None:
        self.assertEqual("active", normalize_status(" ENABLED "))

    def test_unknown_status_is_not_guessed(self) -> None:
        with self.assertRaisesRegex(ValueError, "Unsupported status"):
            normalize_status("maybe later")


if __name__ == "__main__":
    unittest.main()
```

The important professional habit is the error on unknown status values. The script refuses to pretend that every messy value is safe to repair automatically.

## ⚠️ Common Mistakes

- Using `.title()` on every field, including emails, IDs, URLs, or codes.
- Replacing unknown values with `"other"` without recording a warning.
- Cleaning text directly inside file-writing code.
- Destroying extra spaces in fields where spacing may carry meaning.
- Failing silently when a required text value is blank.

## 💡 Reminder

Use cleanup rules that you can explain to another person and defend during a review.

## 🧼 Clean-Code Lens

- Keep one function per cleanup rule.
- Use mapping dictionaries for approved label conversions.
- Raise clear errors for unsupported values.
- Preserve raw input separately from cleaned output.
- Write tests for valid, blank, and unknown values.

## 🧪 Practice Tasks

1. Add `normalize_email()` that trims spaces and lowercases the email address.
2. Add `normalize_department()` with a small approved mapping such as `ops`, `sales`, and `support`.
3. Create a warning message when a nickname field is blank instead of failing the whole row.
4. Write tests for values with tabs, repeated spaces, and mixed casing.

## ✅ Knowledge Check

1. What is the difference between changing text shape and changing text meaning?
2. Why is `casefold()` useful for comparisons?
3. Why should unknown labels be reported instead of guessed?
4. Which fields should not be blindly title-cased?
5. Why should cleanup functions be tested before file processing is added?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: whitespace vs meaning, comparison normalization, reviewable unknowns, emails and IDs, small-function tests
END

PRACTICE
BEGIN
  EXTEND: email trim lower, department mapping, warning list, whitespace cases
  WATCH: do not hide unsupported labels
END
```

## 🔗 Resources

- [Python 3.14 text sequence type documentation](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 built-in exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Text cleanup should be conservative.
- Normalization helps programs compare messy values.
- Unknown values deserve warnings or errors.
- Raw input and cleaned output are different things.
- Small cleanup functions are easy to test and reuse.

