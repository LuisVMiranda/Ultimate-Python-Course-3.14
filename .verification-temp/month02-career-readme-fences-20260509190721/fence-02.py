from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectFacts:
    name: str
    audience: str
    purpose: str
    features: tuple[str, ...]
    boundaries: tuple[str, ...]


def bullet_list(items: tuple[str, ...]) -> str:
    if not items:
        return "- Not documented yet.\n"
    return "".join(f"- {item}\n" for item in items)


def format_summary(facts: ProjectFacts) -> str:
    return (
        f"# {facts.name}\n\n"
        f"{facts.name} helps {facts.audience} {facts.purpose}.\n\n"
        "## Features\n\n"
        f"{bullet_list(facts.features)}\n"
        "## Current Boundaries\n\n"
        f"{bullet_list(facts.boundaries)}"
    )


facts = ProjectFacts(
    name="Study Ledger",
    audience="Python learners",
    purpose="turn local practice records into a safe public learning log",
    features=(
        "Validates required learning-entry fields.",
        "Writes Markdown output under a controlled generated folder.",
        "Blocks obvious private markers before public sharing.",
    ),
    boundaries=(
        "Does not publish to GitHub automatically.",
        "Does not prove job readiness or production readiness.",
    ),
)

print(format_summary(facts))
