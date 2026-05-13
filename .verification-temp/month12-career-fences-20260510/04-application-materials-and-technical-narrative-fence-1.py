from dataclasses import dataclass


@dataclass(frozen=True)
class ApplicationBrief:
    role_focus: str
    project_name: str
    evidence: tuple[str, ...]
    habits: tuple[str, ...]
    boundary: str
    next_step: str


def render_brief(brief: ApplicationBrief) -> str:
    evidence = ", ".join(brief.evidence)
    habits = ", ".join(brief.habits)
    return (
        f"I am targeting {brief.role_focus}. "
        f"My strongest matching project is {brief.project_name}, supported by {evidence}. "
        f"It demonstrates {habits}. "
        f"Boundary: {brief.boundary} "
        f"Next improvement: {brief.next_step}"
    )


brief = ApplicationBrief(
    role_focus="junior Python automation work",
    project_name="Fictional CSV Reconciliation Tool",
    evidence=("README", "unit tests", "sample output"),
    habits=("input validation", "clear error messages", "repeatable checks"),
    boundary="Uses fictional local data and does not connect to real accounts.",
    next_step="Add clearer edge-case documentation.",
)

print(render_brief(brief))