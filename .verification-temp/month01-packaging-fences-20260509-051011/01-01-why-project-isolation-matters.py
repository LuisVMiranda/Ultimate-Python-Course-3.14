from __future__ import annotations

import sys
from pathlib import Path


def environment_report() -> dict[str, str | bool]:
    return {
        "python_executable": sys.executable,
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "in_virtual_environment": sys.prefix != sys.base_prefix,
        "current_folder": str(Path.cwd()),
    }


def main() -> None:
    for name, value in environment_report().items():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
