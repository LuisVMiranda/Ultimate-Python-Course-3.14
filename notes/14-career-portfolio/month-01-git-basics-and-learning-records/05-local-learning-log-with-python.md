# 05 - Local Learning Log With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Store learning entries in a local JSON file.
- Validate required fields before formatting public notes.
- Keep file operations simple and testable.
- Use Python 3.14 standard-library tools for a small portfolio helper.
- Explain why local validation should happen before public sharing.

## 🧠 Layman Explanation

A notebook can hold learning notes, but code can help you keep them consistent. If every entry has the same fields, you can sort, validate, and turn those entries into a public log later.

This lesson builds the middle step: a local JSON learning log. JSON is a readable data format that Python can load and save with the standard library.

> Mental model: local JSON is the private workshop; the public Markdown log is the display window.

## 🌍 Why This Matters

Professional work often separates raw records from published reports. A team may collect issue data, validate it, and then publish a changelog. A data analyst may clean raw rows before creating an executive summary. A developer may gather test results before writing release notes.

Your learning log follows the same pattern. Keep structured local entries first. Publish only safe, reviewed evidence.

## 📚 Concept Walkthrough

| Step | Purpose | Professional Habit |
|---|---|---|
| Store entries | Keep progress in a reusable format | Use structured data |
| Validate fields | Catch missing or vague records | Fail early |
| Scan content | Avoid private or inflated claims | Protect trust |
| Format output | Produce readable public notes | Separate data from presentation |
| Test behavior | Prove simple rules work | Make evidence reliable |

## 💻 Code Example

This example validates entries and writes them to a local JSON file under `generated/`. It uses fictional data only.

```python
from pathlib import Path
import json


REQUIRED_FIELDS = ("date", "topic", "evidence", "next_action")
PRIVATE_MARKERS = ("secret", "password", "token", "customer", "address")


def validate_entry(entry: dict[str, str]) -> list[str]:
    problems: list[str] = []
    for field in REQUIRED_FIELDS:
        if not entry.get(field, "").strip():
            problems.append(f"missing {field}")
    combined_text = " ".join(entry.values()).lower()
    for marker in PRIVATE_MARKERS:
        if marker in combined_text:
            problems.append(f"private marker found: {marker}")
    return problems


def save_entries(path: Path, entries: list[dict[str, str]]) -> None:
    all_problems = [validate_entry(entry) for entry in entries]
    if any(all_problems):
        raise ValueError(f"Cannot save invalid learning entries: {all_problems}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entries, indent=2), encoding="utf-8")


entries = [
    {
        "date": "2026-05-09",
        "topic": "Git staging",
        "evidence": "Practiced reviewing status before staging README changes",
        "next_action": "Write a clearer commit message for the next change",
    }
]

save_entries(Path("generated/month01-career-learning-log/entries.json"), entries)
print("Saved validated local learning entries.")
```

The script is intentionally small. It teaches the shape of validation without introducing databases, web apps, or authentication.

## ⚠️ Common Mistakes

- Saving entries without checking required fields.
- Mixing private reflections with public portfolio text.
- Using real names, addresses, employers, or client details in sample data.
- Formatting Markdown before the data is clean.
- Treating JSON validation as proof that the learning claim is strong.

## 💡 Reminder

Validate local records before turning them into public evidence.

## 🧼 Clean-Code Lens

- Keep validation separate from saving.
- Use `Path` for file locations instead of manual string joining.
- Use UTF-8 when reading and writing Markdown or JSON.
- Keep generated training output in a predictable folder.
- Raise clear errors when required evidence is missing.

## 🧪 Practice Tasks

1. Add a `reflection` field for private local notes, then explain why it should not appear in public output.
2. Add a check that rejects vague evidence such as `studied stuff`.
3. Load entries from JSON and print a one-line summary for each entry.
4. Write two clean fictional entries and one blocked entry, then predict which one should fail.

## ✅ Knowledge Check

1. Why is JSON useful for local learning records?
2. Why should validation happen before Markdown formatting?
3. What does `Path(...).parent.mkdir(parents=True, exist_ok=True)` prepare?
4. Why should public examples use fictional data?
5. What is one limitation of the validation shown here?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: structured fields, reusable data, standard library
END

QUESTION 2
BEGIN
  CONSIDER: missing fields, private markers, safer output
END

QUESTION 3
BEGIN
  CONSIDER: output folder, nested directories, safe rerun
END

QUESTION 4
BEGIN
  CONSIDER: privacy, consent, public repository
END

QUESTION 5
BEGIN
  CONSIDER: simple markers, human review, claim quality
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Git Book: Recording Changes to the Repository](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository)

## 🧭 Takeaways

- Structured local records make public summaries easier to produce.
- Validation catches missing fields and obvious privacy risks.
- File-writing code should be predictable and safe to rerun.
- Public learning evidence still needs human review.
