from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolkitPlan:
    name: str
    input_source: str
    output_folder: Path
    execution_models: tuple[str, ...]
    safety_rules: tuple[str, ...]


def build_plan() -> ToolkitPlan:
    return ToolkitPlan(
        name="fictional-support-performance-toolkit",
        input_source="local fictional ticket records",
        output_folder=Path("generated/month12-concurrent-toolkit"),
        execution_models=("sequential validation", "async fake enrichment", "bounded thread queue", "cached summaries"),
        safety_rules=(
            "no live network calls",
            "no shell execution",
            "no secrets or private records",
            "generated output only",
        ),
    )


def describe_plan(plan: ToolkitPlan) -> str:
    models = ", ".join(plan.execution_models)
    rules = "; ".join(plan.safety_rules)
    return f"{plan.name}: {models}. Safety: {rules}."


if __name__ == "__main__":
    print(describe_plan(build_plan()))