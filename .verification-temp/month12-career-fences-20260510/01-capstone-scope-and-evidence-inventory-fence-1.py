from dataclasses import dataclass


@dataclass(frozen=True)
class EvidenceItem:
    project: str
    problem: str
    proof: tuple[str, ...]
    limit: str
    next_action: str


def inventory_status(item: EvidenceItem) -> str:
    if len(item.proof) >= 3 and "not" in item.limit.lower():
        return "ready_for_review"
    return "needs_more_evidence"


items = [
    EvidenceItem(
        project="Fictional CSV Reconciliation Tool",
        problem="Compares local CSV rows and reports mismatches for practice data.",
        proof=("README", "unit tests", "sample output"),
        limit="Not connected to real bank accounts or real customer data.",
        next_action="Add one screenshot or copied terminal output.",
    ),
    EvidenceItem(
        project="Practice Portfolio Index",
        problem="Organizes sanitized project summaries into one review page.",
        proof=("README",),
        limit="Not a public deployment.",
        next_action="Add tests for missing summaries.",
    ),
]

for item in items:
    print(item.project, inventory_status(item))