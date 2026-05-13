# Text and HTML Dashboard Rendering

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Render monthly finance metrics as a plain-text dashboard.
- Render a small escaped HTML report with the Python standard library.
- Explain why HTML output must escape user-controlled labels.
- Keep presentation code separate from calculation code.

## 🧠 Layman Explanation

A dashboard is the front window of a report. It does not need every detail, but it should show the important totals clearly. A good dashboard is like a clean scoreboard: easy to scan, honest about what it measures, and careful not to hide the underlying report.

> Key mental model: rendering should display trusted report data, not recalculate it.

In this lesson, rendering means turning an already-built report dictionary into text or HTML. Calculation happened earlier. Presentation happens here.

## 🌍 Why This Matters

Finance reporting tools often need multiple output formats:

| Format | Useful For | Risk To Manage |
|---|---|---|
| Plain text | Terminal review, logs, quick previews | Poor alignment can hide errors |
| JSON | Programmatic use and tests | Not friendly for quick human scanning |
| HTML | Shareable local dashboard | Unescaped labels can inject markup |
| CSV | Spreadsheet handoff | Loses nested structure |

Even local HTML should escape labels. A fictional category like `<Travel>` should display as text, not become markup.

## 📚 Concept Walkthrough

| Layer | Responsibility | Example |
|---|---|---|
| Calculation | Create totals | `income`, `expenses`, `net_flow` |
| Schema | Store stable fields | report dictionary |
| Rendering | Display fields | text table or HTML page |
| Escaping | Treat labels as text | `html.escape(category)` |

Rendering code should not read the CSV again. It should accept a report object and produce a string. That makes it easy to test with a tiny fixture.

## 💻 Code Example

This example renders the same report as terminal text and escaped HTML.

```python
from __future__ import annotations

from html import escape


def render_text_dashboard(report: dict[str, object]) -> str:
    category_expenses = report["category_expenses"]
    if not isinstance(category_expenses, dict):
        raise TypeError("category_expenses must be a dictionary.")

    lines = [
        f"Monthly Finance Report: {report['period']} ({report['currency']})",
        "=" * 48,
        f"Income:   {report['income']}",
        f"Expenses: {report['expenses']}",
        f"Net flow: {report['net_flow']}",
        "",
        "Category expenses:",
    ]
    for category, total in category_expenses.items():
        lines.append(f"- {category}: {total}")
    return "\n".join(lines)


def render_html_dashboard(report: dict[str, object]) -> str:
    category_expenses = report["category_expenses"]
    if not isinstance(category_expenses, dict):
        raise TypeError("category_expenses must be a dictionary.")

    rows = "\n".join(
        f"<tr><td>{escape(str(category))}</td><td>{escape(str(total))}</td></tr>"
        for category, total in category_expenses.items()
    )
    period = escape(str(report["period"]))
    currency = escape(str(report["currency"]))
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Monthly Finance Report {period}</title>
</head>
<body>
  <h1>Monthly Finance Report {period}</h1>
  <p>Currency: {currency}</p>
  <ul>
    <li>Income: {escape(str(report["income"]))}</li>
    <li>Expenses: {escape(str(report["expenses"]))}</li>
    <li>Net flow: {escape(str(report["net_flow"]))}</li>
  </ul>
  <table>
    <thead><tr><th>Category</th><th>Expenses</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
</body>
</html>"""


sample_report = {
    "period": "2026-04",
    "currency": "USD",
    "income": "3200.00",
    "expenses": "1379.35",
    "net_flow": "1820.65",
    "category_expenses": {"<Rent>": "1250.00", "Groceries": "129.35"},
}

print(render_text_dashboard(sample_report))
print()
print(render_html_dashboard(sample_report).splitlines()[0])
```

The HTML renderer escapes category names and values. The text renderer is intended for local terminal review, not public sharing.

## ⚠️ Common Mistakes

- Recalculating totals during rendering, which creates a second source of truth.
- Writing HTML with unescaped labels from imported data.
- Making the dashboard so detailed that it becomes harder to scan than the full report.
- Formatting amounts differently in JSON, text, and HTML.
- Treating local-only HTML as automatically safe.

## 💡 Reminder

Renderers should be simple functions: report in, formatted string out.

## 🧼 Clean-Code Lens

- Keep renderers pure when possible.
- Escape values that appear in HTML.
- Use the same formatted money strings across all output formats.
- Keep dashboard labels neutral and factual.
- Test renderers with small report dictionaries before connecting them to files.

## 🧪 Practice Tasks

1. Add a text line for `record_count`.
2. Add an HTML footer that states the report is educational and not financial advice.
3. Add a renderer test that checks `<Rent>` appears escaped in HTML.
4. Add a rule that raises an error if required report keys are missing.

## ✅ Knowledge Check

1. Why should rendering code avoid recalculating totals?
2. What does `html.escape` protect against in this lesson?
3. Why might plain text be useful even if JSON already exists?
4. What makes a dashboard different from a full report?
5. Why should labels stay neutral in financial dashboard output?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: one source of truth, easier tests
  CONSIDER: imported labels can contain markup-like text
  WATCH: dashboard is a summary, not a decision maker
END

PRACTICE
BEGIN
  DISPLAY: record_count from report schema
  ESCAPE: all HTML-visible values
  ASSERT: &lt;Rent&gt; appears, raw tag does not
  VALIDATE: required key set before rendering
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: html](https://docs.python.org/3.14/library/html.html)
- [Official Python 3.14 documentation: string formatting](https://docs.python.org/3.14/library/string.html#format-string-syntax)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- Dashboards should display report data, not secretly recompute it.
- HTML output must escape labels and values that came from data.
- Plain text, JSON, and HTML can share one report schema when formatting is disciplined.
