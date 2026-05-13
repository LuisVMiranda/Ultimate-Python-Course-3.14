from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GateStep:
    name: str
    command: tuple[str, ...]
    purpose: str
    required: bool = True


def build_quality_gate(package_name: str) -> list[GateStep]:
    cleaned = package_name.strip().replace("-", "_")
    if not cleaned.isidentifier():
        raise ValueError("package name must be a valid Python identifier")

    return [
        GateStep(
            name="compile package",
            command=("python", "-m", "compileall", f"src/{cleaned}"),
            purpose="catch syntax errors before tests import modules",
        ),
        GateStep(
            name="run tests",
            command=("python", "-m", "pytest", "tests"),
            purpose="verify user-visible behavior",
        ),
        GateStep(
            name="show package metadata",
            command=("python", "-m", "pip", "show", cleaned),
            purpose="inspect installed package metadata after editable install",
            required=False,
        ),
    ]


def format_gate(steps: list[GateStep]) -> str:
    lines = ["Local Quality Gate", "=================="]
    for step in steps:
        requirement = "required" if step.required else "optional"
        lines.append(f"- {step.name} ({requirement}): {' '.join(step.command)}")
        lines.append(f"  Purpose: {step.purpose}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_gate(build_quality_gate("support_tools")))