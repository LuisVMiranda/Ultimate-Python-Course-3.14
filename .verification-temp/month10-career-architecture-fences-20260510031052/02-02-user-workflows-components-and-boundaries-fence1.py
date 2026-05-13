from dataclasses import dataclass


@dataclass(frozen=True)
class WorkflowStep:
    name: str
    component: str
    responsibility: str
    boundary: str


def describe_workflow(steps: list[WorkflowStep]) -> str:
    lines = ["Fictional system workflow:"]
    for index, step in enumerate(steps, 1):
        lines.append(f"{index}. {step.name} -> {step.component}: {step.responsibility}")
        lines.append(f"   Boundary: {step.boundary}")
    return "\n".join(lines)


workflow = [
    WorkflowStep(
        name="Learner enters fictional project notes",
        component="Input loader",
        responsibility="Collects local text fields for review.",
        boundary="Does not connect to live accounts.",
    ),
    WorkflowStep(
        name="System checks the notes",
        component="Validator",
        responsibility="Finds missing evidence and unsafe public details.",
        boundary="Does not rewrite the learner's claims silently.",
    ),
    WorkflowStep(
        name="System writes review output",
        component="Report renderer",
        responsibility="Creates local Markdown and JSON summaries.",
        boundary="Does not publish files online.",
    ),
]

print(describe_workflow(workflow))