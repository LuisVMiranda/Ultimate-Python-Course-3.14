from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class ConfigDecision(StrEnum):
    ACCEPT = "accept"
    REJECT = "reject"
    IGNORE = "ignore"


@dataclass(frozen=True)
class ConfigPackage:
    version: int
    sample_interval_seconds: int
    report_level: str
    enable_verbose_diagnostics: bool


@dataclass(frozen=True)
class ConfigReview:
    decision: ConfigDecision
    reason: str


def review_config(package: ConfigPackage, current_version: int) -> ConfigReview:
    if package.version <= current_version:
        return ConfigReview(ConfigDecision.IGNORE, "config is not newer than the active version")
    if not 5 <= package.sample_interval_seconds <= 3600:
        return ConfigReview(ConfigDecision.REJECT, "sample interval is outside the safe teaching range")
    if package.report_level not in {"summary", "normal", "debug"}:
        return ConfigReview(ConfigDecision.REJECT, "report level is not supported")
    if package.enable_verbose_diagnostics and package.report_level != "debug":
        return ConfigReview(ConfigDecision.REJECT, "verbose diagnostics require debug report level")
    return ConfigReview(ConfigDecision.ACCEPT, "config is newer and within safe policy")


def package_from_mapping(data: dict[str, Any]) -> ConfigPackage:
    return ConfigPackage(
        version=int(data["version"]),
        sample_interval_seconds=int(data["sample_interval_seconds"]),
        report_level=str(data["report_level"]).strip().lower(),
        enable_verbose_diagnostics=bool(data["enable_verbose_diagnostics"]),
    )


def demo() -> None:
    samples = [
        {"version": 2, "sample_interval_seconds": 30, "report_level": "normal", "enable_verbose_diagnostics": False},
        {"version": 2, "sample_interval_seconds": 1, "report_level": "normal", "enable_verbose_diagnostics": False},
        {"version": 1, "sample_interval_seconds": 60, "report_level": "summary", "enable_verbose_diagnostics": False},
    ]
    for raw in samples:
        package = package_from_mapping(raw)
        review = review_config(package, current_version=1)
        print(f"version {package.version}: {review.decision} ({review.reason})")


if __name__ == "__main__":
    demo()