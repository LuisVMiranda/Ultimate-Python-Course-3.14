from dataclasses import dataclass


@dataclass(frozen=True)
class PortfolioEvidence:
    layout_reviewed: bool
    metadata_reviewed: bool
    docs_reviewed: bool
    tests_reviewed: bool
    dependencies_reviewed: bool
    artifacts_reviewed: bool
    reproducibility_notes_present: bool
    release_owner_approval: bool


def classify_portfolio(evidence: PortfolioEvidence) -> str:
    required = (
        evidence.layout_reviewed,
        evidence.metadata_reviewed,
        evidence.docs_reviewed,
        evidence.tests_reviewed,
        evidence.dependencies_reviewed,
        evidence.artifacts_reviewed,
        evidence.reproducibility_notes_present,
    )
    if not all(required):
        return "portfolio evidence incomplete"
    if not evidence.release_owner_approval:
        return "release candidate evidence only"
    return "approved for a controlled release workflow"


demo = PortfolioEvidence(
    layout_reviewed=True,
    metadata_reviewed=True,
    docs_reviewed=True,
    tests_reviewed=True,
    dependencies_reviewed=True,
    artifacts_reviewed=True,
    reproducibility_notes_present=True,
    release_owner_approval=False,
)

print(classify_portfolio(demo))
