from dataclasses import dataclass


ALLOWED_ACTIONS = {"review_code", "validate_input", "redact_log", "write_tests"}


@dataclass(frozen=True)
class SecurityScenario:
    asset: str
    actor: str
    action: str
    has_written_scope: bool
    touches_external_system: bool


def classify_scenario(scenario: SecurityScenario) -> list[str]:
    findings: list[str] = []

    if scenario.action not in ALLOWED_ACTIONS:
        findings.append("Stop: action is outside this defensive lesson scope.")

    if not scenario.has_written_scope:
        findings.append("Get written scope before security testing.")

    if scenario.touches_external_system:
        findings.append("Use local fixtures instead of touching external systems.")

    if not scenario.asset.strip():
        findings.append("Name the asset before judging risk.")

    if not findings:
        findings.append("Proceed with defensive local review.")

    return findings


def main() -> None:
    example = SecurityScenario(
        asset="training signup form",
        actor="course learner",
        action="validate_input",
        has_written_scope=True,
        touches_external_system=False,
    )
    for finding in classify_scenario(example):
        print(f"- {finding}")


if __name__ == "__main__":
    main()
