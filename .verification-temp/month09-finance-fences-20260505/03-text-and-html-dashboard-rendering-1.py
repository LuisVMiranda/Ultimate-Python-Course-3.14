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
