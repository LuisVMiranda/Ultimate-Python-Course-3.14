from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


SUPPORTED_SYSTEMS = {"Windows", "Linux"}


@dataclass(frozen=True)
class PlatformFacts:
    system: str
    has_git: bool
    python_name: str


@dataclass(frozen=True)
class UtilityPlan:
    status: str
    cache_subdir: str
    notes: tuple[str, ...]


def choose_cache_subdir(facts: PlatformFacts) -> str:
    if facts.system == "Windows":
        return "AppDataLocalStyleCache"
    if facts.system == "Linux":
        return ".cache-style"
    return "portable-cache"


def build_utility_plan(facts: PlatformFacts, workspace: Path) -> UtilityPlan:
    notes: list[str] = []
    if facts.system not in SUPPORTED_SYSTEMS:
        return UtilityPlan("unsupported", "portable-cache", ("Unsupported operating system",))

    if not workspace.exists():
        return UtilityPlan("blocked", choose_cache_subdir(facts), ("Workspace does not exist",))

    if facts.has_git:
        notes.append("Git-dependent review steps are available.")
    else:
        notes.append("Git is unavailable; use filesystem-only checks.")

    notes.append(f"Use current Python launcher: {facts.python_name}")
    return UtilityPlan("ready", choose_cache_subdir(facts), tuple(notes))


if __name__ == "__main__":
    windows = PlatformFacts(system="Windows", has_git=True, python_name="python.exe")
    linux = PlatformFacts(system="Linux", has_git=False, python_name="python")
    print(build_utility_plan(windows, Path.cwd()))
    print(build_utility_plan(linux, Path.cwd()))
