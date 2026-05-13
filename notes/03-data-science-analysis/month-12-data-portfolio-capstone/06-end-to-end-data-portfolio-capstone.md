# End-To-End Data Portfolio Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a complete data portfolio analysis pipeline.
- Validate input contracts and privacy boundaries.
- Prepare account data, calculate segment metrics, and trace claims.
- Generate a Markdown report, JSON evidence, and reproducibility manifest.
- Test successful output, privacy failures, and weak-evidence failures.

## 🧠 Layman Explanation

This capstone is the full practice project. It is a small data analysis factory: raw synthetic account data goes in, checked portfolio artifacts come out.

The factory refuses unsafe inputs. It writes evidence beside the report. It records the input fingerprint. It includes tests so the project is more than a polished screenshot.

> Key mental model: portfolio quality means the project can be read, rerun, checked, and safely published.

## 🌍 Why This Matters

This is the final month of the Data Science and Analysis realm. A learner who completes it can show employers a practical workflow: planning, contracts, cleaning, analysis, communication, publication safety, and testing.

The project uses synthetic customer-retention data. The business question is realistic, but the data is safe for public practice.

## 📚 Concept Walkthrough

| Pipeline Step | Responsibility | Evidence Produced |
|---|---|---|
| Validate | Check required columns and private fields | Clear failures before output |
| Prepare | Convert types and create risk score | Prepared CSV |
| Analyze | Aggregate segment metrics | Evidence JSON |
| Claim | Write traceable recommendation | Claim object in evidence |
| Publish | Render Markdown and manifest | Report and reproducibility metadata |
| Test | Verify safe and unsafe paths | Regression confidence |

The project stays intentionally lightweight. It uses pandas, standard-library file handling, and `unittest` rather than a dashboard framework. That keeps the capstone focused on the data workflow.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "account_id",
    "segment",
    "monthly_revenue",
    "support_tickets",
    "usage_score",
    "renewed",
}
PRIVATE_HINTS = ("name", "email", "phone", "address", "comment", "ssn")
CONTRACT_VERSION = "portfolio-analysis-v1"
MIN_ACCOUNTS_PER_SEGMENT = 2


@dataclass(frozen=True)
class Claim:
    claim_id: str
    statement: str
    evidence_metric: str
    evidence_value: float
    limitation: str
    next_action: str


@dataclass(frozen=True)
class PortfolioOutputs:
    prepared_csv: Path
    report_md: Path
    evidence_json: Path
    manifest_json: Path


def private_columns(columns: list[str]) -> list[str]:
    return [
        column
        for column in columns
        if any(hint in column.lower() for hint in PRIVATE_HINTS)
    ]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_contract(frame: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    private = private_columns(list(frame.columns))
    if private:
        raise ValueError(f"Private columns cannot be published: {private}")


def prepare_accounts(frame: pd.DataFrame) -> pd.DataFrame:
    validate_contract(frame)
    clean = frame.copy()
    clean["account_id"] = clean["account_id"].astype(str).str.strip()
    clean["segment"] = clean["segment"].astype(str).str.strip()
    clean["monthly_revenue"] = pd.to_numeric(clean["monthly_revenue"], errors="coerce")
    clean["support_tickets"] = pd.to_numeric(clean["support_tickets"], errors="coerce")
    clean["usage_score"] = pd.to_numeric(clean["usage_score"], errors="coerce")
    clean["renewed"] = clean["renewed"].astype(str).str.lower().map({"yes": True, "no": False})

    checked_columns = ["account_id", "segment", "monthly_revenue", "support_tickets", "usage_score", "renewed"]
    if clean[checked_columns].isna().any().any():
        raise ValueError("Portfolio input contains missing or unparseable required values.")
    if clean["account_id"].duplicated().any():
        raise ValueError("Account identifiers must be unique.")
    if (clean[["monthly_revenue", "support_tickets"]] < 0).any().any():
        raise ValueError("Revenue and support ticket counts cannot be negative.")
    if ((clean["usage_score"] < 0) | (clean["usage_score"] > 100)).any():
        raise ValueError("Usage score must be between 0 and 100.")

    clean["retention_risk_score"] = (
        (100 - clean["usage_score"]) * 0.5
        + clean["support_tickets"].clip(upper=10) * 3
        + (~clean["renewed"]).astype(int) * 20
    ).round(1)
    return clean


def segment_metrics(prepared: pd.DataFrame) -> pd.DataFrame:
    summary = (
        prepared.groupby("segment", as_index=False)
        .agg(
            accounts=("account_id", "nunique"),
            average_risk=("retention_risk_score", "mean"),
            renewal_rate=("renewed", "mean"),
            monthly_revenue=("monthly_revenue", "sum"),
            average_usage=("usage_score", "mean"),
        )
        .sort_values(["average_risk", "monthly_revenue"], ascending=False)
    )
    return summary.loc[summary["accounts"] >= MIN_ACCOUNTS_PER_SEGMENT].copy()


def build_priority_claim(summary: pd.DataFrame) -> Claim:
    if summary.empty:
        raise ValueError("No segment has enough records for a publishable portfolio claim.")

    top = summary.iloc[0]
    segment = str(top["segment"])
    risk = float(top["average_risk"])
    revenue = float(top["monthly_revenue"])

    return Claim(
        claim_id="highest-retention-risk-segment",
        statement=f"{segment} is the first segment to review for retention outreach.",
        evidence_metric="average_risk",
        evidence_value=round(risk, 2),
        limitation="The analysis uses synthetic observational data and does not prove the cause of renewal behavior.",
        next_action=f"Review onboarding, support volume, and usage patterns for {segment} before changing policy.",
    )


def render_report(summary: pd.DataFrame, claim: Claim, generated_at: str) -> str:
    display = summary.copy()
    display["average_risk"] = display["average_risk"].round(1)
    display["renewal_rate"] = (display["renewal_rate"] * 100).round(1).astype(str) + "%"
    display["monthly_revenue"] = display["monthly_revenue"].map(lambda value: f"${value:,.0f}")
    rows = [
        "| Segment | Accounts | Average Risk | Renewal Rate | Monthly Revenue | Average Usage |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in display.itertuples(index=False):
        rows.append(
            f"| {row.segment} | {row.accounts} | {row.average_risk} | "
            f"{row.renewal_rate} | {row.monthly_revenue} | {row.average_usage:.1f} |"
        )
    table = "\n".join(rows)

    return f"""# Customer Retention Portfolio Analysis

Generated at: {generated_at}

## Portfolio Question

Which customer segment should a customer success manager review first for retention outreach?

## Executive Summary

{claim.statement} The supporting metric is `{claim.evidence_metric}` with a value of {claim.evidence_value}.

## Segment Evidence

{table}

## Recommendation

{claim.next_action}

## Limitations

- {claim.limitation}
- Segments with fewer than {MIN_ACCOUNTS_PER_SEGMENT} accounts are excluded from public findings.
- The project uses synthetic data and should not be treated as real business advice.

## Reproducibility

The project writes prepared data, evidence JSON, this Markdown report, and a manifest with the source file hash.
"""


def write_json(path: Path, payload: dict[str, object]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def build_portfolio_package(input_csv: Path, output_dir: Path) -> PortfolioOutputs:
    output_dir.mkdir(parents=True, exist_ok=True)
    prepared_path = output_dir / "accounts_prepared.csv"
    report_path = output_dir / "portfolio-report.md"
    evidence_path = output_dir / "evidence.json"
    manifest_path = output_dir / "manifest.json"

    raw = pd.read_csv(input_csv)
    prepared = prepare_accounts(raw)
    summary = segment_metrics(prepared)
    claim = build_priority_claim(summary)
    generated_at = datetime.now(timezone.utc).isoformat()

    prepared.to_csv(prepared_path, index=False)
    report_path.write_text(render_report(summary, claim, generated_at), encoding="utf-8")

    evidence = {
        "contract_version": CONTRACT_VERSION,
        "generated_at": generated_at,
        "source_rows": int(len(raw)),
        "prepared_rows": int(len(prepared)),
        "published_segments": int(len(summary)),
        "claim": asdict(claim),
        "segments": summary.to_dict(orient="records"),
    }
    write_json(evidence_path, evidence)

    manifest = {
        "contract_version": CONTRACT_VERSION,
        "source_file": input_csv.name,
        "source_sha256": sha256_file(input_csv),
        "artifacts": {
            "prepared_csv": prepared_path.name,
            "report_md": report_path.name,
            "evidence_json": evidence_path.name,
        },
        "publishable": True,
        "limitation": "Synthetic portfolio data; aggregate findings only.",
    }
    write_json(manifest_path, manifest)

    return PortfolioOutputs(
        prepared_csv=prepared_path,
        report_md=report_path,
        evidence_json=evidence_path,
        manifest_json=manifest_path,
    )


class PortfolioCapstoneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "portfolio-capstone"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def write_accounts(self, rows: list[dict[str, object]], name: str = "accounts.csv") -> Path:
        path = self.workspace / name
        pd.DataFrame(rows).to_csv(path, index=False)
        return path

    def sample_rows(self) -> list[dict[str, object]]:
        return [
            {"account_id": "A-100", "segment": "Enterprise", "monthly_revenue": 1400, "support_tickets": 8, "usage_score": 62, "renewed": "yes"},
            {"account_id": "A-101", "segment": "Enterprise", "monthly_revenue": 1800, "support_tickets": 11, "usage_score": 55, "renewed": "no"},
            {"account_id": "A-102", "segment": "Startup", "monthly_revenue": 300, "support_tickets": 2, "usage_score": 88, "renewed": "yes"},
            {"account_id": "A-103", "segment": "Startup", "monthly_revenue": 500, "support_tickets": 3, "usage_score": 82, "renewed": "yes"},
        ]

    def test_package_writes_report_evidence_and_manifest(self) -> None:
        source = self.write_accounts(self.sample_rows())
        outputs = build_portfolio_package(source, self.workspace / "public")

        self.assertTrue(outputs.prepared_csv.exists())
        self.assertIn("Customer Retention Portfolio Analysis", outputs.report_md.read_text(encoding="utf-8"))

        evidence = json.loads(outputs.evidence_json.read_text(encoding="utf-8"))
        manifest = json.loads(outputs.manifest_json.read_text(encoding="utf-8"))
        self.assertEqual(CONTRACT_VERSION, evidence["contract_version"])
        self.assertEqual(2, evidence["published_segments"])
        self.assertTrue(manifest["publishable"])
        self.assertEqual(64, len(manifest["source_sha256"]))

    def test_private_columns_are_rejected(self) -> None:
        rows = self.sample_rows()
        rows[0]["customer_email"] = "person@example.com"
        source = self.write_accounts(rows, "private.csv")

        with self.assertRaisesRegex(ValueError, "Private columns"):
            build_portfolio_package(source, self.workspace / "public")

    def test_tiny_segments_are_not_publishable(self) -> None:
        source = self.write_accounts(
            [
                {"account_id": "A-100", "segment": "Enterprise", "monthly_revenue": 1400, "support_tickets": 8, "usage_score": 62, "renewed": "yes"}
            ],
            "tiny.csv",
        )

        with self.assertRaisesRegex(ValueError, "enough records"):
            build_portfolio_package(source, self.workspace / "public")


if __name__ == "__main__":
    unittest.main()
```

This capstone is intentionally small enough to understand and serious enough to defend. A learner can publish the report, evidence, manifest, and tests as a portfolio project while keeping raw real-world data out of public view.

## ⚠️ Common Mistakes

- Calling a project complete when it only contains a notebook screenshot.
- Publishing row-level data without reviewing privacy risk.
- Saving a report but not the evidence used to create it.
- Writing claims that cannot be traced to a stored metric.
- Testing only successful output and ignoring unsafe inputs.

## 💡 Reminder

A strong portfolio capstone proves the workflow, not just the final chart.

## 🧼 Clean-Code Lens

- Keep validation, preparation, aggregation, claim creation, rendering, and file writing separate.
- Use dataclasses for structured outputs and claims.
- Store evidence as JSON for review.
- Hash source files for rerun traceability.
- Test privacy failures and weak-evidence failures.

## 🧪 Practice Tasks

1. Add a chart output and record it in the manifest.
2. Add a second claim for the lowest renewal rate.
3. Add a command-line wrapper that accepts input and output paths.
4. Add a test for duplicate account identifiers.
5. Write a portfolio README that explains how to rerun the project.

## ✅ Knowledge Check

1. What makes this project end-to-end?
2. Why does the capstone write both evidence JSON and a Markdown report?
3. Why is `source_sha256` useful in the manifest?
4. Which tests protect publication safety?
5. Why should the recommendation ask for review before policy change?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: validate, prepare, analyze, report, manifest, tests
  WATCH: public portfolio evidence must be safe, traceable, and reproducible
END

PRACTICE
BEGIN
  EXTEND: chart artifact, second claim, CLI, duplicate test, README
  VERIFY: artifact paths, privacy blocks, source hash, rerun steps
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [pandas user guide: IO tools](https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html)
- [pandas user guide: Group by split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)

## 🧭 Takeaways

- A portfolio capstone should be safe to inspect and possible to rerun.
- Evidence artifacts make claims auditable.
- Tests turn portfolio polish into engineering proof.
