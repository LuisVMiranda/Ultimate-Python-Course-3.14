# Building A Static HTML KPI Dashboard

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a static HTML dashboard from Python.
- Escape text that appears in HTML.
- Render aggregate tables without exposing raw records.
- Write dashboard files with explicit paths and encoding.
- Explain when static dashboards are enough.

## 🧠 Layman Explanation

A static dashboard is like a printed report with web-page formatting. It does not need a live server or database connection when someone opens it. Python calculates the numbers, writes an HTML file, and the browser displays the result.

> Key mental model: static dashboards are simple artifacts, not always simple analysis.

## 🌍 Why This Matters

Many analyst jobs do not need a complex web app for every report. A daily HTML dashboard in a shared folder, attached to an email, or published to an internal static site can be enough. The professional challenge is to generate it safely: escape text, aggregate private data, document freshness, and keep the code testable.

Python 3.14 includes `html.escape` for safe text display, and pandas can render aggregate tables with `DataFrame.to_html`.

## 📚 Concept Walkthrough

| Dashboard Part | Purpose | Safety Habit |
|---|---|---|
| Metric cards | Show top-level signals | Use validated metric values |
| Aggregate table | Show supporting detail | Avoid raw customer rows |
| Freshness note | Explain data date | Do not hide stale inputs |
| HTML escaping | Display text safely | Escape titles, labels, and notes |
| Output path | Store artifact | Write to a known dashboard folder |

`DataFrame.to_html` escapes table content by default. That default is useful because dashboards often include labels that came from source systems.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class Card:
    label: str
    value: str
    status: str


def render_cards(cards: list[Card]) -> str:
    parts = []
    for card in cards:
        parts.append(
            f"""
            <section class="card {escape(card.status)}">
              <p>{escape(card.label)}</p>
              <strong>{escape(card.value)}</strong>
            </section>
            """
        )
    return "\n".join(parts)


def build_dashboard_html(title: str, cards: list[Card], table: pd.DataFrame, freshness_note: str) -> str:
    safe_table = table.to_html(index=False, classes="summary-table", escape=True)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{escape(title)}</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; color: #202124; }}
    .cards {{ display: flex; gap: 1rem; flex-wrap: wrap; }}
    .card {{ border: 1px solid #d0d7de; border-radius: 6px; padding: 1rem; min-width: 12rem; }}
    .watch {{ border-left: 6px solid #b54708; }}
    .ok {{ border-left: 6px solid #1f7a4d; }}
    table {{ border-collapse: collapse; margin-top: 1rem; width: 100%; }}
    th, td {{ border-bottom: 1px solid #d0d7de; padding: .5rem; text-align: left; }}
  </style>
</head>
<body>
  <h1>{escape(title)}</h1>
  <p>{escape(freshness_note)}</p>
  <main class="cards">
    {render_cards(cards)}
  </main>
  <h2>Channel Summary</h2>
  {safe_table}
</body>
</html>
"""


def write_dashboard(output_path: Path) -> Path:
    cards = [
        Card("Total visits", "12,400", "ok"),
        Card("Signup conversion", "7.4%", "watch"),
        Card("Revenue", "$42,800", "ok"),
    ]
    table = pd.DataFrame(
        [
            {"channel": "Search", "visits": 6400, "conversion": "8.1%"},
            {"channel": "Email", "visits": 2600, "conversion": "6.9%"},
        ]
    )
    html = build_dashboard_html("Weekly KPI Dashboard", cards, table, "Data through 2026-04-30.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path


dashboard_path = write_dashboard(Path("dashboard-output") / "index.html")
print(dashboard_path)
```

This is not a production web app. It is a safe, shareable report artifact for a controlled audience.

## ⚠️ Common Mistakes

- Inserting raw labels into HTML without escaping.
- Showing customer-level rows when aggregate metrics are enough.
- Writing files to whatever directory the script happens to run from.
- Forgetting to include a freshness note.
- Treating a static file as if it has authentication.

## 💡 Reminder

Static HTML is shareable, but not private by itself. Put only publication-safe content inside the file.

## 🧼 Clean-Code Lens

- Keep HTML rendering in its own functions.
- Escape text values before placing them in HTML.
- Use `Path` for output locations.
- Keep CSS simple and readable.
- Generate aggregate tables, not raw data dumps.

## 🧪 Practice Tasks

1. Add a fourth metric card for average order value.
2. Add a dashboard footer with the contract version.
3. Change the table to show team-level support metrics.
4. Add a test that checks the generated HTML contains `<html lang="en">`.
5. Add a warning note when any card has status `watch`.

## ✅ Knowledge Check

1. Why can a static dashboard be enough for some workflows?
2. What does `html.escape` protect against?
3. Why should dashboard tables usually be aggregate tables?
4. Why should output paths be explicit?
5. Why is a freshness note part of dashboard quality?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: shareable artifact, escaped labels, aggregate publication, controlled paths, data recency
  WATCH: static files do not provide access control
END

PRACTICE
BEGIN
  ADD: card, footer, table variant, HTML structure test
  CHECK: warning note when status equals watch
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: html](https://docs.python.org/3.14/library/html.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [pandas API reference: DataFrame.to_html](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.to_html.html)
- [pandas user guide: Table visualization](https://pandas.pydata.org/pandas-docs/stable/user_guide/style.html)

## 🧭 Takeaways

- Static dashboards can be practical when the audience and publication path are controlled.
- HTML escaping is part of dashboard safety, not a cosmetic detail.
- A dashboard artifact should contain aggregate, fresh, and explainable information.
