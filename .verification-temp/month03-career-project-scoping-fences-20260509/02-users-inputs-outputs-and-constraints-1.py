from dataclasses import dataclass


PRIVATE_MARKERS = ("password", "secret", "token", "home address", "real customer")


@dataclass(frozen=True)
class UtilityWorkflow:
    user: str
    input_data: str
    output_data: str
    constraints: tuple[str, ...]


def review_workflow(workflow: UtilityWorkflow) -> list[str]:
    issues: list[str] = []
    combined = " ".join((workflow.user, workflow.input_data, workflow.output_data)).lower()
    if "fictional" not in workflow.input_data.lower():
        issues.append("Input should state that sample data is fictional.")
    if "local" not in workflow.input_data.lower():
        issues.append("Input should stay local for this beginner project.")
    if "markdown" not in workflow.output_data.lower():
        issues.append("Output should name the report format.")
    if not workflow.constraints:
        issues.append("At least one constraint is required.")
    for marker in PRIVATE_MARKERS:
        if marker in combined:
            issues.append(f"Private marker found: {marker}")
    return issues


workflow = UtilityWorkflow(
    user="beginner Python learner",
    input_data="local fictional JSON practice entries",
    output_data="Markdown weekly summary",
    constraints=("No credentials", "No real personal records", "No cloud sync"),
)

print(review_workflow(workflow))