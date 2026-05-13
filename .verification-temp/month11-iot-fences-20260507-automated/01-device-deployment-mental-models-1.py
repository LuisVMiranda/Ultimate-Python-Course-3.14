from dataclasses import dataclass


@dataclass(frozen=True)
class ReleaseRiskInput:
    version: str
    rollout_percent: int
    has_rollback_plan: bool
    touches_actuators: bool
    stores_device_data: bool


def summarize_release_risk(release: ReleaseRiskInput) -> list[str]:
    warnings: list[str] = []

    if not release.version.strip():
        warnings.append("missing release version")
    if not 0 <= release.rollout_percent <= 100:
        warnings.append("rollout percentage must be between 0 and 100")
    if release.rollout_percent > 10:
        warnings.append("large first rollout needs extra approval")
    if not release.has_rollback_plan:
        warnings.append("rollback plan is required")
    if release.touches_actuators:
        warnings.append("actuator behavior needs hardware safety review")
    if release.stores_device_data:
        warnings.append("device data handling needs privacy review")

    if not warnings:
        warnings.append("ready for local dry-run review")

    return warnings


demo_release = ReleaseRiskInput(
    version="2.3.0",
    rollout_percent=5,
    has_rollback_plan=True,
    touches_actuators=False,
    stores_device_data=True,
)

for warning in summarize_release_risk(demo_release):
    print(f"- {warning}")