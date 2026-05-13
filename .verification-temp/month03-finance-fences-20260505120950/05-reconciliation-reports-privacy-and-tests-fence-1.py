from __future__ import annotations

import unittest


def preview_text(value: str, limit: int = 16) -> str:
    clean = " ".join(value.split())
    if len(clean) <= limit:
        return clean
    return clean[:limit] + "..."


def build_reconciliation_report(matches: dict[str, list[dict[str, str]]]) -> dict[str, object]:
    exact = matches.get("exact", [])
    review_needed = matches.get("review_needed", [])
    unmatched_ledger = matches.get("unmatched_ledger", [])
    unmatched_statement = matches.get("unmatched_statement", [])

    return {
        "summary": {
            "exact_count": len(exact),
            "review_needed_count": len(review_needed),
            "unmatched_ledger_count": len(unmatched_ledger),
            "unmatched_statement_count": len(unmatched_statement),
        },
        "exact": exact,
        "review_needed": [
            {
                "transaction_id": row["transaction_id"],
                "statement_id": row["statement_id"],
                "reason": row["reason"],
            }
            for row in review_needed
        ],
        "unmatched_ledger": [
            {
                "transaction_id": row["transaction_id"],
                "amount": row["amount"],
                "description_preview": preview_text(row.get("description", "")),
            }
            for row in unmatched_ledger
        ],
        "unmatched_statement": [
            {
                "statement_id": row["statement_id"],
                "amount": row["amount"],
                "description_preview": preview_text(row.get("description", "")),
            }
            for row in unmatched_statement
        ],
    }


class ReconciliationReportTests(unittest.TestCase):
    def test_report_counts_and_redacts_long_descriptions(self) -> None:
        matches = {
            "exact": [{"transaction_id": "tx-1", "statement_id": "stmt-1"}],
            "review_needed": [],
            "unmatched_ledger": [
                {
                    "transaction_id": "tx-2",
                    "amount": "-42.10",
                    "description": "Fictional private pharmacy purchase",
                }
            ],
            "unmatched_statement": [],
        }

        report = build_reconciliation_report(matches)

        self.assertEqual(report["summary"]["exact_count"], 1)
        self.assertEqual(report["summary"]["unmatched_ledger_count"], 1)
        preview = report["unmatched_ledger"][0]["description_preview"]
        self.assertEqual(preview, "Fictional privat...")


if __name__ == "__main__":
    unittest.main()