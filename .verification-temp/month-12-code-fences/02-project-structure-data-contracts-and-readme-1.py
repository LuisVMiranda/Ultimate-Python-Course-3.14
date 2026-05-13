from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


REQUIRED_COLUMNS = {
    "account_id": "Stable synthetic account identifier",
    "segment": "Customer segment used for grouping",
    "monthly_revenue": "Monthly recurring revenue in whole dollars",
    "support_tickets": "Ticket count during the analysis window",
    "usage_score": "Product usage score from 0 to 100",
    "renewed": "Whether the account renewed during the window",
}


@dataclass(frozen=True)
class ProjectMetadata:
    title: str
    audience: str
    decision: str
    limitation: str


def planned_paths(root: Path) -> dict[str, Path]:
    return {
        "raw_data": root / "data" / "raw" / "accounts.csv",
        "prepared_data": root / "data" / "prepared" / "accounts_prepared.csv",
        "report": root / "reports" / "portfolio-report.md",
        "manifest": root / "reports" / "manifest.json",
    }


def render_data_contract() -> str:
    rows = ["| Column | Meaning |", "|---|---|"]
    for column, meaning in REQUIRED_COLUMNS.items():
        rows.append(f"| `{column}` | {meaning} |")
    return "\n".join(rows)


def render_readme(metadata: ProjectMetadata) -> str:
    return f"""# {metadata.title}

## Audience

{metadata.audience}

## Decision

{metadata.decision}

## Data Contract

{render_data_contract()}

## Reproducibility

Run the pipeline from raw synthetic data to prepared data, report, and manifest.

## Limitation

{metadata.limitation}
"""


metadata = ProjectMetadata(
    title="Customer Retention Portfolio Analysis",
    audience="Customer success manager",
    decision="Prioritize which customer segment needs retention review.",
    limitation="Synthetic data supports portfolio practice, not real business policy.",
)

for label, path in planned_paths(Path("portfolio-project")).items():
    print(f"{label}: {path.as_posix()}")

print(render_readme(metadata))
