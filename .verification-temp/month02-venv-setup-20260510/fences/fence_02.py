from pathlib import Path
import sys


def describe_environment() -> list[str]:
    project_folder = Path.cwd()
    in_virtual_environment = sys.prefix != sys.base_prefix

    return [
        f"Python: {sys.version.split()[0]}",
        f"Project folder: {project_folder}",
        f"Virtual environment active: {in_virtual_environment}",
    ]


def main() -> None:
    for line in describe_environment():
        print(line)


if __name__ == "__main__":
    main()