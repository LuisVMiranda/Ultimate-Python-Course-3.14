from pathlib import Path
import subprocess
import sys


def pip_summary() -> str:
    result = subprocess.run(
        [sys.executable, "-m", "pip", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    output = (result.stdout or result.stderr).strip()
    return output or "pip version unavailable"


def describe_environment() -> list[str]:
    project_folder = Path.cwd()
    venv_folder = Path(sys.prefix)
    in_virtual_environment = sys.prefix != sys.base_prefix
    project_checks = {
        "README.md": (project_folder / "README.md").exists(),
        "organizer/": (project_folder / "organizer").is_dir(),
        "tests/": (project_folder / "tests").is_dir(),
        ".venv/pyvenv.cfg": (venv_folder / "pyvenv.cfg").exists(),
    }

    lines = [
        f"Python: {sys.version.split()[0]}",
        f"Executable: {sys.executable}",
        f"Project folder: {project_folder}",
        f"Virtual environment active: {in_virtual_environment}",
        f"Pip summary: {pip_summary()}",
    ]

    for label, exists in project_checks.items():
        lines.append(f"{label}: {exists}")

    return lines


def main() -> None:
    for line in describe_environment():
        print(line)


if __name__ == "__main__":
    main()
