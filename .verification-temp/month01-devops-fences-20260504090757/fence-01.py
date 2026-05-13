from __future__ import annotations

import json
import platform
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class RuntimeSnapshot:
    python_version: str
    executable_name: str
    implementation: str
    platform_name: str
    working_directory_name: str
    in_virtual_environment: bool


def collect_runtime_snapshot() -> RuntimeSnapshot:
    return RuntimeSnapshot(
        python_version=platform.python_version(),
        executable_name=Path(sys.executable).name,
        implementation=platform.python_implementation(),
        platform_name=platform.system() or "unknown",
        working_directory_name=Path.cwd().name or str(Path.cwd()),
        in_virtual_environment=sys.prefix != sys.base_prefix,
    )


def main() -> None:
    snapshot = collect_runtime_snapshot()
    print(json.dumps(asdict(snapshot), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
