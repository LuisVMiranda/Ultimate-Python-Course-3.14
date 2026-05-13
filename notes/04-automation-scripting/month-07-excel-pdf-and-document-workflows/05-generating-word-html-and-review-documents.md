# Generating Word, HTML, And Review Documents

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a simple Word document with `python-docx`.
- Generate a print-friendly HTML report with escaped text.
- Choose between editable and fixed review formats.
- Keep document generation separate from analysis logic.
- Explain how document outputs can leak private data if not reviewed.

## 🧠 Layman Explanation

An office report is a story built from data. The spreadsheet may hold the details, but a manager often needs a short written summary. Python can draft that summary, but it should still be easy for a human to review before it is sent.

> Key mental model: generate documents that explain the data, then let people review the message before publication.

## 🌍 Why This Matters

Workplace automation often ends with a document: a weekly status memo, an audit summary, a customer-ready report, or a print-ready HTML page. These outputs are more persuasive than raw tables, so errors can do more damage. Good scripts:

- escape user-controlled text in HTML;
- keep private row data out of public summaries;
- include a generation note;
- label assumptions and warnings;
- avoid hiding important facts in formatting.

## 📚 Concept Walkthrough

| Output | Best For | Automation Concern |
|---|---|---|
| DOCX | Editable manager reports | Human edits can diverge from generated source. |
| HTML | Browser review and print-to-PDF | Escape text and keep styling simple. |
| Markdown | Developer-friendly notes | Less familiar to non-technical teams. |
| PDF | Final fixed-layout handoff | Rendering usually needs external software. |

## 💻 Code Example

This example creates both a Word document and an HTML report from the same summary data. The HTML path uses `html.escape()` so text is treated as text, not markup.

```python
from html import escape
from pathlib import Path
from docx import Document


def build_manager_docx(summary: dict[str, object], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    document.add_heading("Weekly Office Summary", level=1)
    document.add_paragraph(f"Team: {summary['team']}")
    document.add_paragraph(f"Open items: {summary['open_items']}")
    document.add_paragraph(f"Main risk: {summary['main_risk']}")
    document.add_paragraph("Review note: verify private details before sending outside the team.")
    document.save(path)
    return path


def build_print_ready_html(summary: dict[str, object], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Weekly Office Summary</title>
</head>
<body>
  <h1>Weekly Office Summary</h1>
  <p><strong>Team:</strong> {escape(str(summary['team']))}</p>
  <p><strong>Open items:</strong> {escape(str(summary['open_items']))}</p>
  <p><strong>Main risk:</strong> {escape(str(summary['main_risk']))}</p>
  <p><em>Review private details before sharing externally.</em></p>
</body>
</html>
"""
    path.write_text(html, encoding="utf-8", newline="\n")
    return path


if __name__ == "__main__":
    report = {
        "team": "Operations",
        "open_items": 7,
        "main_risk": "Delayed vendor response <needs review>",
    }
    output = Path("generated-office-output")
    print(build_manager_docx(report, output / "manager-summary.docx").name)
    print(build_print_ready_html(report, output / "manager-summary.html").name)
```

## ⚠️ Common Mistakes

- Generating a polished report from unvalidated data.
- Forgetting to escape HTML text that came from users or spreadsheets.
- Sending generated documents without a review note.
- Mixing private row-level details into an executive summary.
- Assuming DOCX, HTML, and PDF are interchangeable.

## 💡 Reminder

Documents communicate decisions. Make the source, assumptions, warnings, and review status visible.

## 🧼 Clean-Code Lens

- Build documents from clean summary objects.
- Escape HTML output.
- Keep styling modest and readable.
- Put generation functions behind tests.
- Store generated documents in predictable output folders.

## 🧪 Practice Tasks

1. Add a small table of department metrics to the DOCX report.
2. Add a `Generated from reviewed data` note to the HTML report.
3. Add an optional `warnings` list to both outputs.
4. Add a check that refuses to build a public report when private fields are present.

## ✅ Knowledge Check

1. Why is `html.escape()` important in the HTML report?
2. When is DOCX a better output than HTML?
3. Why should document generation happen after data validation?
4. What risk comes from including row-level private details in a summary?
5. Why is a review note useful in generated documents?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: user text, markup injection, browser rendering
END

CHECK 2
BEGIN
  CONSIDER: editable report, manager review, Word workflow
END

CHECK 3
BEGIN
  CONSIDER: prevent misleading polished output
END

CHECK 4
BEGIN
  CONSIDER: privacy, over-sharing, audience mismatch
END

CHECK 5
BEGIN
  CONSIDER: human approval, assumptions, handoff clarity
END
```

## 🔗 Resources

- [Official Python 3.14 html documentation](https://docs.python.org/3.14/library/html.html)
- [Official Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [python-docx official quickstart](https://python-docx.readthedocs.io/en/latest/user/quickstart.html)

## 🧭 Takeaways

- Document generation turns data into communication, so review matters.
- HTML output must escape text from users, spreadsheets, or external systems.
- DOCX is useful for editable reports; HTML is useful for lightweight review and print workflows.

