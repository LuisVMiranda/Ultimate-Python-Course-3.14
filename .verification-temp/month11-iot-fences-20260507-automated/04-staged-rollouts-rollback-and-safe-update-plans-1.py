from dataclasses import dataclass


@dataclass(frozen=True)
class UpdatePlanInput:
    version: str
    rollout_percent: int
    rollback_version: str
    touches_actuators: bool
    package_verified: bool
    minimum_battery_percent: int


@dataclass(frozen=True)
class DryRunPlan:
    approved_for_dry_run: bool
    steps: tuple[str, ...]
    blockers: tuple[str, ...]


def build_dry_run_plan(update: UpdatePlanInput) -> DryRunPlan:
    blockers: list[str] = []
    steps: list[str] = []

    if not update.version.strip():
        blockers.append("release version is missing")
    if not update.package_verified:
        blockers.append("package integrity has not passed")
    if not 0 <= update.rollout_percent <= 10:
        blockers.append("first rollout must stay between 0 and 10 percent")
    if not update.rollback_version.strip():
        blockers.append("rollback version is required")
    if update.minimum_battery_percent < 40:
        blockers.append("minimum battery threshold is too low for this teaching policy")
    if update.touches_actuators:
        blockers.append("actuator changes require a separate manual safety review")

    if not blockers:
        steps.extend([
            f"prepare release {update.version}",
            f"target first rollout: {update.rollout_percent} percent",
            f"require battery at or above {update.minimum_battery_percent} percent",
            "monitor health reports before expanding rollout",
            f"keep rollback version {update.rollback_version} available",
        ])

    return DryRunPlan(
        approved_for_dry_run=not blockers,
        steps=tuple(steps),
        blockers=tuple(blockers),
    )


plan = build_dry_run_plan(UpdatePlanInput(
    version="2.3.0",
    rollout_percent=5,
    rollback_version="2.2.1",
    touches_actuators=False,
    package_verified=True,
    minimum_battery_percent=60,
))

print(plan)