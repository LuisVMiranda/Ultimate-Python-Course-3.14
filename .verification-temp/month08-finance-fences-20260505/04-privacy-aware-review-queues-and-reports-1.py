from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class ReviewFlag:
    subject_id: str
    account_id: str
    reason_code: str
    severity: str
    explanation: str


@dataclass(frozen=True)
class ReviewQueueItem:
    masked_subject: str
    masked_account: str
    reason_code: str
    severity: str
    explanation: str


def mask_identifier(identifier: str, visible: int = 4) -> str:
    clean = identifier.strip().upper()
    if len(clean) <= visible:
        return "*" * len(clean)
    return f"{'*' * (len(clean) - visible)}{clean[-visible:]}"


def build_queue_item(flag: ReviewFlag) -> ReviewQueueItem:
    return ReviewQueueItem(
        masked_subject=mask_identifier(flag.subject_id),
        masked_account=mask_identifier(flag.account_id),
        reason_code=flag.reason_code,
        severity=flag.severity,
        explanation=flag.explanation,
    )


def severity_rank(severity: str) -> int:
    ranks = {"high": 0, "medium": 1, "low": 2}
    return ranks.get(severity, 9)


def build_review_report(flags: list[ReviewFlag]) -> dict[str, object]:
    queue = [build_queue_item(flag) for flag in flags]
    queue.sort(key=lambda item: (severity_rank(item.severity), item.reason_code, item.masked_subject))
    return {
        "report_type": "educational_suspicious_transaction_review",
        "limits": [
            "Flags are review prompts, not fraud conclusions.",
            "The report uses fictional local data only.",
            "Masked identifiers are included only for classroom traceability.",
        ],
        "flag_count": len(queue),
        "queue": [asdict(item) for item in queue],
    }


def write_report(report: dict[str, object], path: Path) -> None:
    path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")


flags = [
    ReviewFlag("TXN-1001", "ACCT-DEMO-99", "HIGH_AMOUNT_REVIEW", "medium", "Amount meets review threshold."),
    ReviewFlag("ACCT-DEMO-99:2026-05-05", "ACCT-DEMO-99", "DAILY_VELOCITY_REVIEW", "high", "Daily activity needs review."),
]
report = build_review_report(flags)
print(json.dumps(report, indent=2, sort_keys=True))
