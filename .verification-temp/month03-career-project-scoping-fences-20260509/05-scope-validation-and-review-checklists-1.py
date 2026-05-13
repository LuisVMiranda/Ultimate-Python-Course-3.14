from pathlib import Path
import json


REQUIRED_FIELDS = ("name", "audience", "workflow", "features", "limits", "acceptance_checks")
BLOCKED_TERMS = ("password", "secret", "token", ".env", "production ready", "guaranteed")


def validate_scope(scope: dict[str, object]) -> dict[str, object]:
    blockers: list[str] = []
    warnings: list[str] = []
    for field in REQUIRED_FIELDS:
        if not scope.get(field):
            blockers.append(f"Missing required field: {field}")

    features = scope.get("features", ())
    if isinstance(features, list) and len(features) > 4:
        blockers.append("Too many first-version features.")

    text = json.dumps(scope).lower()
    for term in BLOCKED_TERMS:
        if term in text:
            blockers.append(f"Blocked term found: {term}")

    if "fictional" not in text:
        warnings.append("State whether sample data is fictional.")

    return {
        "ready_for_human_review": not blockers,
        "blockers": blockers,
        "warnings": warnings,
    }


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


scope = {
    "name": "Practice Summary Helper",
    "audience": "beginner Python learners",
    "workflow": "summarize local fictional practice entries",
    "features": ["validate entries", "write Markdown summary"],
    "limits": ["fictional data only", "no accounts", "no cloud sync"],
    "acceptance_checks": ["missing date is rejected", "summary includes total minutes"],
}

report = validate_scope(scope)
write_report(Path("generated/month03-scope-validation/scope-review.json"), report)
print(report["ready_for_human_review"])