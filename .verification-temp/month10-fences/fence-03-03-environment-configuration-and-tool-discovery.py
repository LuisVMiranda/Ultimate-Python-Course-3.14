from __future__ import annotations

import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path


TRUE_VALUES = {"1", "true", "yes", "on"}
FALSE_VALUES = {"0", "false", "no", "off"}
SECRET_MARKERS = ("TOKEN", "SECRET", "PASSWORD", "KEY")


@dataclass(frozen=True)
class UtilityConfig:
    cache_dir: Path
    dry_run: bool
    python_executable: Path
    git_executable: Path | None


def parse_bool(value: str | None, default: bool = True) -> bool:
    if value is None or value.strip() == "":
        return default
    normalized = value.strip().lower()
    if normalized in TRUE_VALUES:
        return True
    if normalized in FALSE_VALUES:
        return False
    raise ValueError(f"invalid boolean value: {value!r}")


def load_config(env: dict[str, str] | None = None) -> UtilityConfig:
    source = os.environ if env is None else env
    cache_value = source.get("AUTOMATION_CACHE_DIR", ".verification-temp/month10-cache")
    cache_dir = Path(cache_value).expanduser()
    dry_run = parse_bool(source.get("AUTOMATION_DRY_RUN"), default=True)
    return UtilityConfig(
        cache_dir=cache_dir,
        dry_run=dry_run,
        python_executable=Path(sys.executable),
        git_executable=Path(found) if (found := shutil.which("git")) else None,
    )


def safe_environment_summary(env: dict[str, str]) -> list[str]:
    summary: list[str] = []
    for name in sorted(env):
        if any(marker in name.upper() for marker in SECRET_MARKERS):
            summary.append(f"{name}=<redacted>")
        else:
            summary.append(f"{name}=<present>")
    return summary


if __name__ == "__main__":
    config = load_config({"AUTOMATION_DRY_RUN": "yes"})
    print(f"dry_run={config.dry_run}")
    print(f"python={config.python_executable.name}")
    print(f"git_available={config.git_executable is not None}")
    print(safe_environment_summary({"API_TOKEN": "abc", "AUTOMATION_DRY_RUN": "yes"}))
