# KPI Dashboard Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a tested KPI dashboard generator from CSV input.
- Validate dashboard schema, numeric fields, and publication boundaries.
- Generate HTML and JSON dashboard artifacts.
- Record refresh metadata and status.
- Test the capstone under Python 3.14 with pandas.

## 🧠 Layman Explanation

This capstone is a small reporting machine. You feed it a checked CSV file. It calculates the dashboard metrics, blocks unsafe private columns, writes a web page, writes JSON evidence, and proves the important paths with tests.

It is intentionally lightweight. It does not need a server, account system, or JavaScript framework to teach the dashboard habits that matter first.

> Key mental model: a professional dashboard builder protects the numbers before it decorates the page.

## 🌍 Why This Matters

Portfolio dashboards often focus only on screenshots. This capstone shows stronger evidence: data contracts, metric logic, privacy rules, generated artifacts, metadata, and tests. Those habits prepare learners for analyst, BI, data operations, and junior data science support work where dashboards must be trusted repeatedly.

The data is synthetic marketing and support data. The public dashboard shows aggregate channel metrics only.

## 📚 Concept Walkthrough

| Capstone Stage | Responsibility | Quality Habit |
|---|---|---|
| Load | Read CSV input | Use explicit paths and UTF-8 output |
| Validate | Check schema, types, and private fields | Fail before rendering unsafe data |
| Calculate | Build KPI cards and channel summary | Keep calculation separate from HTML |
| Render | Write static HTML | Escape text and avoid raw records |
| Evidence | Write metrics JSON and metadata | Make refresh reviewable |
| Test | Cover good and bad paths | Prevent dashboard regressions |

This capstone uses pandas for tabular operations and the standard library for paths, HTML escaping, JSON, dataclasses, timestamps, hashing, and tests.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from html import escape
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"date", "channel", "visits", "signups", "revenue", "tickets"}
PRIVATE_COLUMN_HINTS = ("name", "email", "phone", "comment")
MIN_PUBLIC_CHANNEL_ROWS = 2
CONTRACT_VERSION = "kpi-dashboard-v1"


@dataclass(frozen=True)
class MetricCard:
    key: str
    label: str
    value: str
    status: str
    note: str


def fingerprint_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def private_columns(columns: list[str]) -> list[str]:
    return [
        column
        for column in columns
        if any(hint in column.lower() for hint in PRIVATE_COLUMN_HINTS)
    ]


def prepare_input(frame: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required dashboard columns: {sorted(missing)}")

    private = private_columns(list(frame.columns))
    if private:
        raise ValueError(f"Private columns cannot be published in this dashboard: {private}")

    clean = frame.copy()
    clean["date"] = pd.to_datetime(clean["date"], errors="coerce")
    for column in ["visits", "signups", "revenue", "tickets"]:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")

    if clean[["date", "visits", "signups", "revenue", "tickets"]].isna().any().any():
        raise ValueError("Dashboard input contains unparseable dates or numbers.")
    if (clean[["visits", "signups", "revenue", "tickets"]] < 0).any().any():
        raise ValueError("Dashboard numeric inputs cannot be negative.")
    if (clean["signups"] > clean["visits"]).any():
        raise ValueError("Signups cannot exceed visits.")

    return clean


def calculate_cards(clean: pd.DataFrame) -> list[MetricCard]:
    visits = float(clean["visits"].sum())
    signups = float(clean["signups"].sum())
    revenue = float(clean["revenue"].sum())
    tickets = float(clean["tickets"].sum())
    conversion = signups / visits if visits else 0.0
    revenue_per_signup = revenue / signups if signups else 0.0
    tickets_per_signup = tickets / signups if signups else 0.0

    return [
        MetricCard("visits", "Total visits", f"{visits:,.0f}", "ok", "Top-of-funnel traffic."),
        MetricCard("conversion", "Signup conversion", f"{conversion:.1%}", "watch" if conversion < 0.08 else "ok", "Share of visits that became signups."),
        MetricCard("revenue_per_signup", "Revenue per signup", f"${revenue_per_signup:,.2f}", "watch" if revenue_per_signup < 40 else "ok", "Revenue efficiency signal."),
        MetricCard("tickets_per_signup", "Tickets per signup", f"{tickets_per_signup:.2f}", "watch" if tickets_per_signup > 0.25 else "ok", "Support load created by new users."),
    ]


def channel_summary(clean: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        clean.groupby("channel", as_index=False)
        .agg(
            row_count=("channel", "size"),
            visits=("visits", "sum"),
            signups=("signups", "sum"),
            revenue=("revenue", "sum"),
            tickets=("tickets", "sum"),
        )
        .sort_values("visits", ascending=False)
    )
    public = grouped.loc[grouped["row_count"] >= MIN_PUBLIC_CHANNEL_ROWS].copy()
    public["conversion"] = (public["signups"] / public["visits"]).fillna(0).map(lambda value: f"{value:.1%}")
    public["revenue"] = public["revenue"].map(lambda value: f"${value:,.2f}")
    return public[["channel", "visits", "signups", "conversion", "revenue", "tickets"]]


def render_dashboard(cards: list[MetricCard], summary: pd.DataFrame, generated_at: str) -> str:
    card_html = "\n".join(
        f"""
        <section class="card {escape(card.status)}">
          <p>{escape(card.label)}</p>
          <strong>{escape(card.value)}</strong>
          <span>{escape(card.status.upper())}: {escape(card.note)}</span>
        </section>
        """
        for card in cards
    )
    table_html = summary.to_html(index=False, escape=True, classes="summary-table")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>KPI Dashboard</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; color: #1f2328; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr)); gap: 1rem; }}
    .card {{ border: 1px solid #d0d7de; border-radius: 6px; padding: 1rem; }}
    .ok {{ border-left: 6px solid #1f7a4d; }}
    .watch {{ border-left: 6px solid #b54708; }}
    .card p {{ margin: 0 0 .5rem; }}
    .card strong {{ display: block; font-size: 1.6rem; margin-bottom: .5rem; }}
    .card span {{ color: #57606a; }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 1rem; }}
    th, td {{ border-bottom: 1px solid #d0d7de; padding: .5rem; text-align: left; }}
  </style>
</head>
<body>
  <h1>KPI Dashboard</h1>
  <p>Generated at {escape(generated_at)}. Small channel groups are suppressed.</p>
  <main class="cards">
    {card_html}
  </main>
  <h2>Channel Summary</h2>
  <p>Aggregate publication table. No customer-level rows are included.</p>
  {table_html}
</body>
</html>
"""


def build_dashboard(input_csv: Path, output_dir: Path) -> dict[str, object]:
    source_hash = fingerprint_file(input_csv)
    frame = pd.read_csv(input_csv)
    clean = prepare_input(frame)
    cards = calculate_cards(clean)
    summary = channel_summary(clean)
    generated_at = datetime.now(timezone.utc).isoformat()

    output_dir.mkdir(parents=True, exist_ok=True)
    html_path = output_dir / "index.html"
    metrics_path = output_dir / "metrics.json"
    metadata_path = output_dir / "metadata.json"

    html_path.write_text(render_dashboard(cards, summary, generated_at), encoding="utf-8")
    metrics_payload = {
        "contract_version": CONTRACT_VERSION,
        "cards": [asdict(card) for card in cards],
        "channel_count": int(len(summary)),
    }
    metrics_path.write_text(json.dumps(metrics_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    metadata = {
        "generated_at": generated_at,
        "input_file": input_csv.name,
        "input_sha256": source_hash,
        "source_rows": int(len(clean)),
        "published_channel_rows": int(len(summary)),
        "outputs": [html_path.name, metrics_path.name],
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return metadata


class KpiDashboardTests(unittest.TestCase):
    def test_dashboard_writes_public_artifacts(self) -> None:
        work = Path(".kpi-dashboard-test-work")
        if work.exists():
            shutil.rmtree(work)
        try:
            work.mkdir()
            input_csv = work / "dashboard.csv"
            input_csv.write_text(
                "\n".join(
                    [
                        "date,channel,visits,signups,revenue,tickets",
                        "2026-04-01,Search,1000,100,6000,20",
                        "2026-04-02,Search,1200,110,7000,25",
                        "2026-04-01,Email,500,50,2600,8",
                        "2026-04-02,Email,650,40,2100,9",
                        "2026-04-01,VIP,20,2,400,1",
                    ]
                ),
                encoding="utf-8",
            )
            output_dir = work / "site"
            metadata = build_dashboard(input_csv, output_dir)
            html = (output_dir / "index.html").read_text(encoding="utf-8")
            metrics = json.loads((output_dir / "metrics.json").read_text(encoding="utf-8"))

            self.assertIn("<html lang=\"en\">", html)
            self.assertIn("Small channel groups are suppressed", html)
            self.assertNotIn(">VIP<", html)
            self.assertEqual(5, metadata["source_rows"])
            self.assertEqual(2, metrics["channel_count"])
        finally:
            if work.exists():
                shutil.rmtree(work)

    def test_private_columns_fail_before_rendering(self) -> None:
        frame = pd.DataFrame(
            [{"date": "2026-04-01", "channel": "Search", "visits": 10, "signups": 1, "revenue": 100, "tickets": 0, "customer_email": "person@example.com"}]
        )
        with self.assertRaisesRegex(ValueError, "Private columns"):
            prepare_input(frame)


if __name__ == "__main__":
    unittest.main()
```

The capstone creates real files and tests the important dashboard promises: valid artifacts, private-column blocking, and small-channel suppression.

## ⚠️ Common Mistakes

- Adding a dashboard framework before the metric contract is stable.
- Publishing raw rows because they are easier than aggregate tables.
- Forgetting to escape metric text in generated HTML.
- Treating a screenshot as enough portfolio evidence.
- Skipping tests for private data and small-segment rules.

## 💡 Reminder

A dashboard portfolio project is stronger when it includes validation, tests, and metadata beside the visual artifact.

## 🧼 Clean-Code Lens

- Keep loading, validation, calculation, rendering, and writing in separate functions.
- Use named constants for contract version and publication thresholds.
- Make public output aggregate by design.
- Write JSON evidence so tests and reviewers can inspect the result.
- Keep the capstone runnable without credentials or external services.

## 🧪 Practice Tasks

1. Add a `refunds` column and a net revenue metric.
2. Add a previous-period comparison card.
3. Add `suppressed_channel_count` to `metrics.json`.
4. Add a test for negative visits.
5. Write a portfolio README section explaining the dashboard contract.

## ✅ Knowledge Check

1. Why does the capstone block private columns before rendering?
2. Why does the dashboard write both HTML and JSON?
3. What does small-channel suppression protect?
4. Why is static HTML a reasonable first dashboard target?
5. What makes this capstone stronger than a screenshot-only dashboard?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: publication boundary, machine-readable evidence, re-identification, lightweight artifact, tests and contract
  WATCH: visual polish cannot replace dashboard correctness
END

PRACTICE
BEGIN
  ADD: refunds, prior-period card, suppressed count, negative-input test
  WRITE: portfolio contract explanation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: html](https://docs.python.org/3.14/library/html.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [pandas API reference: DataFrame.to_html](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.to_html.html)
- [pandas user guide: Group by split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)

## 🧭 Takeaways

- A professional dashboard generator validates data before rendering.
- HTML, JSON, and metadata artifacts make the dashboard reviewable.
- Privacy rules, small-segment suppression, and tests are part of dashboard engineering.
