UNSAFE_CLAIMS = ("published", "guaranteed safe", "production ready", "approved release")


def unsafe_claims_in(text: str) -> list[str]:
    lowered = text.lower()
    return sorted(claim for claim in UNSAFE_CLAIMS if claim in lowered)


def portfolio_story(report: dict[str, object]) -> str:
    blockers = list(report.get("blockers", []))
    warnings = list(report.get("warnings", []))
    strengths = list(report.get("strengths", []))
    remaining_gates = list(report.get("remaining_gates", []))

    status = "blocked" if blockers else "local evidence ready for review"
    lines = [
        f"Status: {status}.",
        f"Evidence reviewed: {', '.join(strengths) if strengths else 'none recorded'}.",
        f"Warnings: {', '.join(warnings) if warnings else 'none recorded'}.",
        f"Remaining gates: {', '.join(remaining_gates) if remaining_gates else 'none recorded'}.",
        "Boundary: no upload, package-index contact, credential read, or release approval is claimed.",
    ]
    return "\n".join(lines)


demo_report = {
    "blockers": [],
    "warnings": ["clean install test still required"],
    "strengths": ["metadata", "README", "tests", "dependency notes", "artifact notes"],
    "remaining_gates": ["independent rebuild", "release-owner approval"],
}

story = portfolio_story(demo_report)
print(story)
print(unsafe_claims_in(story))
