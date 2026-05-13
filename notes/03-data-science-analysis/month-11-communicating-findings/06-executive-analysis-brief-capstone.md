# Executive Analysis Brief Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a tested executive analysis brief generator.
- Validate aggregate support and revenue data before writing findings.
- Block private columns and unsafe publication inputs.
- Generate Markdown and JSON evidence artifacts.
- Test the capstone under Python 3.14 with pandas.

## 🧠 Layman Explanation

This capstone is a small briefing desk. It reads checked aggregate data, calculates the few metrics an executive needs, writes a concise Markdown brief, saves evidence as JSON, and refuses to publish private-looking columns.

It is not trying to automate judgment away. It gives the analyst a reliable first draft and evidence pack that still needs human review.

> Key mental model: a brief generator should make evidence easier to review, not make decisions without accountability.

## 🌍 Why This Matters

Employers value analysts who can move from messy data to clear, responsible communication. A portfolio project that includes only a chart is weaker than one that includes validation, evidence, limitations, publication boundaries, and tests.

The data in this capstone is synthetic and aggregate. It uses support queue and revenue metrics because those are common business analysis scenarios, but it avoids names, emails, comments, and row-level customer details.

## 📚 Concept Walkthrough

| Capstone Stage | Responsibility | Quality Habit |
|---|---|---|
| Load | Read aggregate CSV data | Use explicit paths and checked columns |
| Validate | Check schema, numeric values, and privacy hints | Fail before writing unsafe briefs |
| Analyze | Calculate decision-ready metrics | Keep numbers separate from prose |
| Write | Produce Markdown brief | Use concise, careful wording |
| Evidence | Save JSON metrics and limitations | Make claims auditable |
| Test | Cover good and unsafe paths | Prevent communication regressions |

The brief has a narrow audience: an operations leader deciding whether support routing needs review before the next weekly planning meeting.

## 💻 Code Example

```python
from __future__ import annotations

import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "week",
    "segment",
    "tickets",
    "median_reply_hours",
    "satisfaction",
    "revenue_at_risk",
}
PRIVATE_COLUMN_HINTS = ("name", "email", "phone", "comment", "address")
MIN_PUBLIC_SEGMENT_ROWS = 2
CONTRACT_VERSION = "executive-brief-v1"


@dataclass(frozen=True)
class Finding:
    claim: str
    evidence: str
    recommendation: str
    limitation: str
    next_action: str


def private_columns(columns: list[str]) -> list[str]:
    return [
        column
        for column in columns
        if any(hint in column.lower() for hint in PRIVATE_COLUMN_HINTS)
    ]


def prepare_input(frame: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required brief columns: {sorted(missing)}")

    private = private_columns(list(frame.columns))
    if private:
        raise ValueError(f"Private columns cannot be used in the executive brief: {private}")

    clean = frame.copy()
    clean["week"] = pd.to_datetime(clean["week"], errors="coerce")
    for column in ["tickets", "median_reply_hours", "satisfaction", "revenue_at_risk"]:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")

    if clean[["week", "tickets", "median_reply_hours", "satisfaction", "revenue_at_risk"]].isna().any().any():
        raise ValueError("Brief input contains unparseable dates or numeric values.")
    if (clean[["tickets", "median_reply_hours", "revenue_at_risk"]] < 0).any().any():
        raise ValueError("Ticket counts, reply hours, and revenue risk cannot be negative.")
    if ((clean["satisfaction"] < 1) | (clean["satisfaction"] > 5)).any():
        raise ValueError("Satisfaction must use a 1 to 5 scale.")

    return clean


def segment_summary(clean: pd.DataFrame) -> pd.DataFrame:
    summary = (
        clean.groupby("segment", as_index=False)
        .agg(
            weeks=("week", "nunique"),
            tickets=("tickets", "sum"),
            median_reply_hours=("median_reply_hours", "median"),
            satisfaction=("satisfaction", "mean"),
            revenue_at_risk=("revenue_at_risk", "sum"),
        )
        .sort_values(["revenue_at_risk", "tickets"], ascending=False)
    )
    return summary.loc[summary["weeks"] >= MIN_PUBLIC_SEGMENT_ROWS].copy()


def build_primary_finding(summary: pd.DataFrame) -> Finding:
    if summary.empty:
        raise ValueError("No segment has enough aggregate history for publication.")

    top = summary.iloc[0]
    segment = str(top["segment"])
    reply_hours = float(top["median_reply_hours"])
    satisfaction = float(top["satisfaction"])
    revenue_risk = float(top["revenue_at_risk"])

    return Finding(
        claim=f"{segment} is the highest-risk support segment in the current brief.",
        evidence=(
            f"{segment} has ${revenue_risk:,.0f} revenue at risk, "
            f"{reply_hours:.1f} median reply hours, and {satisfaction:.1f}/5 average satisfaction."
        ),
        recommendation="Review routing and escalation rules for this segment before expanding support automation.",
        limitation="The brief uses aggregate weekly data and does not measure ticket complexity or staffing levels.",
        next_action="Audit a sample of recent tickets and label root causes before changing policy.",
    )


def markdown_table(summary: pd.DataFrame) -> str:
    display = summary.copy()
    display["median_reply_hours"] = display["median_reply_hours"].map(lambda value: f"{value:.1f}")
    display["satisfaction"] = display["satisfaction"].map(lambda value: f"{value:.1f}")
    display["revenue_at_risk"] = display["revenue_at_risk"].map(lambda value: f"${value:,.0f}")
    rows = ["| Segment | Weeks | Tickets | Median Reply Hours | Satisfaction | Revenue At Risk |", "|---|---:|---:|---:|---:|---:|"]
    for row in display.itertuples(index=False):
        rows.append(
            f"| {row.segment} | {row.weeks} | {row.tickets} | "
            f"{row.median_reply_hours} | {row.satisfaction} | {row.revenue_at_risk} |"
        )
    return "\n".join(rows)


def render_brief(finding: Finding, summary: pd.DataFrame, generated_at: str) -> str:
    return f"""# Executive Analysis Brief: Support Risk

Generated at: {generated_at}

## Audience And Decision

This brief is for an operations leader deciding whether support routing needs review before the next weekly planning meeting.

## Executive Summary

{finding.claim} {finding.evidence}

## Recommendation

{finding.recommendation}

## Evidence Table

{markdown_table(summary)}

## Limitations

- {finding.limitation}
- Small segment histories are suppressed from the public table.
- This brief does not include customer names, emails, comments, or ticket-level records.

## Next Action

{finding.next_action}
"""


def build_executive_brief(input_csv: Path, output_dir: Path) -> dict[str, object]:
    frame = pd.read_csv(input_csv)
    clean = prepare_input(frame)
    summary = segment_summary(clean)
    finding = build_primary_finding(summary)
    generated_at = datetime.now(timezone.utc).isoformat()

    output_dir.mkdir(parents=True, exist_ok=True)
    brief_path = output_dir / "executive-brief.md"
    evidence_path = output_dir / "evidence.json"

    brief_path.write_text(render_brief(finding, summary, generated_at), encoding="utf-8")
    evidence = {
        "contract_version": CONTRACT_VERSION,
        "generated_at": generated_at,
        "source_file": input_csv.name,
        "source_rows": int(len(clean)),
        "published_segments": int(len(summary)),
        "finding": asdict(finding),
        "segments": summary.to_dict(orient="records"),
    }
    evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    return evidence


class ExecutiveBriefTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "executive-brief-capstone"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def write_csv(self, rows: list[dict[str, object]], name: str = "support.csv") -> Path:
        path = self.workspace / name
        pd.DataFrame(rows).to_csv(path, index=False)
        return path

    def test_brief_and_evidence_are_written(self) -> None:
        source = self.write_csv(
            [
                {"week": "2026-04-06", "segment": "Enterprise", "tickets": 120, "median_reply_hours": 6.5, "satisfaction": 3.7, "revenue_at_risk": 25000},
                {"week": "2026-04-13", "segment": "Enterprise", "tickets": 130, "median_reply_hours": 7.0, "satisfaction": 3.6, "revenue_at_risk": 28000},
                {"week": "2026-04-06", "segment": "Small Business", "tickets": 90, "median_reply_hours": 3.5, "satisfaction": 4.2, "revenue_at_risk": 9000},
                {"week": "2026-04-13", "segment": "Small Business", "tickets": 80, "median_reply_hours": 3.2, "satisfaction": 4.3, "revenue_at_risk": 8500},
            ]
        )
        evidence = build_executive_brief(source, self.workspace / "out")
        brief_text = (self.workspace / "out" / "executive-brief.md").read_text(encoding="utf-8")
        self.assertIn("Enterprise is the highest-risk", brief_text)
        self.assertIn("Limitations", brief_text)
        self.assertEqual(2, evidence["published_segments"])
        self.assertEqual(CONTRACT_VERSION, evidence["contract_version"])

    def test_private_columns_are_blocked(self) -> None:
        source = self.write_csv(
            [
                {"week": "2026-04-06", "segment": "Enterprise", "tickets": 10, "median_reply_hours": 5, "satisfaction": 4, "revenue_at_risk": 1000, "customer_email": "person@example.com"}
            ],
            "unsafe.csv",
        )
        with self.assertRaisesRegex(ValueError, "Private columns"):
            build_executive_brief(source, self.workspace / "out")

    def test_too_little_public_history_fails(self) -> None:
        source = self.write_csv(
            [
                {"week": "2026-04-06", "segment": "Enterprise", "tickets": 10, "median_reply_hours": 5, "satisfaction": 4, "revenue_at_risk": 1000}
            ],
            "thin.csv",
        )
        with self.assertRaisesRegex(ValueError, "enough aggregate history"):
            build_executive_brief(source, self.workspace / "out")


if __name__ == "__main__":
    unittest.main()
```

The capstone keeps calculation, prose, and evidence separate. That makes the project easier to review and easier to improve later.

## ⚠️ Common Mistakes

- Publishing a polished brief without validating the input contract.
- Including private columns because they were present in the source file.
- Writing recommendations without a limitation or next action.
- Using a segment with only one row as if it were stable evidence.
- Testing only the happy path and missing unsafe publication cases.

## 💡 Reminder

A portfolio-ready analysis brief should include the brief, the evidence, the limitations, and the tests.

## 🧼 Clean-Code Lens

- Keep validation, aggregation, finding construction, rendering, and file writing separate.
- Use dataclasses for finding structure.
- Suppress small segment histories from public output.
- Write JSON evidence for auditability.
- Test privacy failures and weak evidence paths, not only successful output.

## 🧪 Practice Tasks

1. Add a second finding for the segment with the lowest satisfaction.
2. Add a review checklist JSON file beside `evidence.json`.
3. Reject briefs when total ticket volume is below a threshold.
4. Add a `methodology` section to the Markdown output.
5. Write a test that proves customer comments are blocked.

## ✅ Knowledge Check

1. Why does the capstone block private-looking columns?
2. Why does the public segment table require at least two weeks?
3. What belongs in JSON evidence that does not belong in the executive summary?
4. Why should limitations be written into the brief?
5. Which tests protect publication safety?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: privacy hints, aggregate history, evidence artifacts, limitations, unsafe paths
  WATCH: polished Markdown is not enough without validation and tests
END

PRACTICE
BEGIN
  EXTEND: finding list, review file, volume threshold, methodology section
  TEST: private comments, low volume, small segments
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [pandas user guide: Group by split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)

## 🧭 Takeaways

- Executive briefs should be generated from checked aggregate evidence.
- Publication safety includes privacy checks, limitations, and small-segment rules.
- Tests make communication artifacts more trustworthy.
