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