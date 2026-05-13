# Staged Rollouts, Rollback, and Safe Update Plans

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain staged rollout and rollback in beginner-friendly language.
- Build a dry-run update plan from release facts.
- Reject risky rollout settings before they affect devices.
- Describe why update pacing matters for constrained and offline devices.

## 🧠 Layman Explanation

A staged rollout is dipping one toe in the water before jumping in. Instead of updating every device immediately, a team updates a small group, watches for problems, pauses if needed, and expands only when the evidence looks healthy.

> Key mental model: a careful rollout makes failure smaller, slower, and easier to recover from.

## 🌍 Why This Matters

IoT and embedded deployments fail differently from ordinary desktop scripts. Some devices may be offline. Some may have weak power. Some may sit in places where a technician cannot reach them quickly. A safe update plan must respect pacing, rollback, monitoring, and device eligibility.

| Planning concern | Safer habit |
|---|---|
| First rollout size | Start with a small percentage |
| Offline devices | Do not assume immediate update |
| Battery level | Require power readiness before applying |
| Actuator changes | Require manual safety approval |
| Failed health checks | Pause rollout and keep rollback available |

## 📚 Concept Walkthrough

A dry-run plan says what would happen without doing it. This is a professional habit because it lets reviewers catch mistakes before the system touches devices. In this course, the dry run is a local report. It does not connect to a fleet manager, open network sockets, run shell commands, or control hardware.

Rollback needs the same discipline as rollout. A team should know the rollback version, what state must be preserved, which data must not be deleted, and what manual steps operators might need.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Calling a plan "staged" while still updating every device at once.
- Ignoring devices that are offline during the first release window.
- Letting an update proceed without rollback details.
- Using low battery thresholds that increase the chance of interrupted updates.
- Combining actuator behavior changes with automatic rollout approval.

## 💡 Reminder

The safest first version of an update planner is a dry-run report that reviewers can read before anything changes.

## 🧼 Clean-Code Lens

- Keep plan inputs explicit and small.
- Return blockers and steps as data, not only printed text.
- Make rollout limits easy to test.
- Keep actuator, power, package, and rollback checks separate enough to review.

## 🧪 Practice Tasks

1. Add a `requires_operator_window` field and block rollout when it is false.
2. Add a second-stage rollout rule that allows up to 25 percent only after a health gate.
3. Write a dry-run plan for an offline-heavy fleet.
4. Draft rollback notes for a release that changes the local buffer format.

## ✅ Knowledge Check

1. What is the purpose of a staged rollout?
2. Why is a dry-run plan useful before real deployment?
3. Why does the example block low battery thresholds?
4. Why does rollback need to be planned before the update?
5. Why are actuator changes handled separately?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: smaller blast radius, review before mutation, interrupted update risk, recovery path, hardware safety
  WATCH: equating dry run with actual deployment
END

PRACTICE
BEGIN
  CONSIDER: operator window, stage-two gate, offline devices, buffer migration rollback
  WATCH: automatic broad rollout or actuator approval
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [NIST Cybersecurity for IoT Program](https://www.nist.gov/itl/applied-cybersecurity/nist-cybersecurity-iot-program)

## 🧭 Takeaways

- Staged rollout limits how much damage a bad update can cause.
- Rollback is part of release design, not an afterthought.
- Dry-run plans are a practical way to teach update strategy without unsafe side effects.
