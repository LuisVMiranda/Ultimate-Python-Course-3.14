from __future__ import annotations

import platform
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class PlatformProfile:
    system: str
    python_version: str
    implementation: str
    is_64bit: bool


def collect_platform_profile() -> PlatformProfile:
    return PlatformProfile(
        system=platform.system() or "Unknown",
        python_version=platform.python_version(),
        implementation=platform.python_implementation(),
        is_64bit=sys.maxsize > 2**32,
    )


def summarize_profile(profile: PlatformProfile) -> str:
    bitness = "64-bit" if profile.is_64bit else "32-bit"
    return (
        f"{profile.implementation} {profile.python_version} "
        f"on {profile.system} ({bitness})"
    )


if __name__ == "__main__":
    profile = collect_platform_profile()
    print(summarize_profile(profile))
    print(asdict(profile))
