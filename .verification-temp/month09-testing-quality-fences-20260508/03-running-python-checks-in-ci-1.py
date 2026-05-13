from __future__ import annotations

from dataclasses import dataclass


PYTHON_COMMAND = "python"


@dataclass(frozen=True)
class CommandStep:
    name: str
    args: list[str]


def build_python_check_plan(use_pytest: bool = True) -> list[CommandStep]:
    steps = [
        CommandStep("show-python-version", [PYTHON_COMMAND, "-c", "import sys; print(sys.version)"]),
        CommandStep("compile-source", [PYTHON_COMMAND, "-m", "compileall", "src", "tests"]),
    ]
    if use_pytest:
        steps.append(CommandStep("run-tests", [PYTHON_COMMAND, "-m", "pytest"]))
    else:
        steps.append(CommandStep("run-unittest", [PYTHON_COMMAND, "-m", "unittest", "discover"]))
    return steps


def command_preview(steps: list[CommandStep]) -> list[str]:
    return [f"{step.name}: {step.args}" for step in steps]


for line in command_preview(build_python_check_plan()):
    print(line)