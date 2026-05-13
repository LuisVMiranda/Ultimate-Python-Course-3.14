from pathlib import Path
import sys


def interpreter_report() -> dict[str, str | bool]:
    executable = Path(sys.executable)

    return {
        "python_version": sys.version.split()[0],
        "executable": str(executable),
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "inside_virtual_environment": sys.prefix != sys.base_prefix,
        "executable_exists": executable.exists(),
    }


def main() -> None:
    for key, value in interpreter_report().items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
