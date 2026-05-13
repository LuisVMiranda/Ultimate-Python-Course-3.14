from __future__ import annotations

import os
from pathlib import Path


def expected_venv_python(project_root: Path) -> Path:
    if os.name == "nt":
        return project_root / ".venv" / "Scripts" / "python.exe"
    return project_root / ".venv" / "bin" / "python"


def setup_commands(project_root: Path) -> list[str]:
    python_path = expected_venv_python(project_root)
    return [
        "py -3.14 -m venv .venv",
        f"{python_path} -m pip --version",
        f"{python_path} -c \"import sys; print(sys.executable)\"",
    ]


def main() -> None:
    root = Path("sample_project").resolve()
    for command in setup_commands(root):
        print(command)


if __name__ == "__main__":
    main()
