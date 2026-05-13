# Device Deployment Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why device deployment is riskier than copying a script onto your own laptop.
- Describe the difference between a release, an update, a rollout, and a rollback.
- Identify the safety, privacy, reliability, and operational questions a device team asks before deployment.
- Build a small local release-risk summary without touching real hardware or networks.

## 🧠 Layman Explanation

Deploying to a device is like sending instructions to a small worker that may be far away, offline, battery-powered, and connected to the physical world. If the instructions are wrong, the worker may stop reporting data, drain its battery, lose local records, or behave unsafely.

> Key mental model: a device release is not "copy the newest code"; it is a controlled decision about what changes, where it changes, how slowly it changes, and how the team recovers.

## 🌍 Why This Matters

Professional IoT teams care about deployment because devices are not always easy to inspect after an update. A web app can often be rolled back from a central server. A field device may be installed in a ceiling, a vehicle, a lab, a warehouse, a greenhouse, or a factory cabinet. Your Python code may be only one part of a larger system with firmware, sensors, actuators, batteries, operators, and maintenance schedules.

| Deployment word | Plain meaning | Professional question |
|---|---|---|
| Release | A prepared version of software and notes | What exactly changed? |
| Update | Applying a release to a device | Which devices are eligible? |
| Rollout | The plan for applying updates gradually | How do we limit blast radius? |
| Rollback | Returning to a known-good state | What happens if the update fails? |
| Manifest | A structured description of the release | Can software and humans inspect the same facts? |

## 📚 Concept Walkthrough

A safe deployment mindset starts before code reaches a device. You should be able to answer these questions:

1. What version is being released?
2. Which device model or Python version is compatible?
3. What package file is expected?
4. What hash proves the local artifact matches the manifest?
5. What changed from the previous release?
6. What rollout percentage is allowed at first?
7. What signal would stop the rollout?
8. What rollback version or manual recovery path exists?

This course keeps the deployment examples local-only. The goal is to learn release thinking, not to build a real updater. Real deployment systems also need authentication, authorization, signed packages, secure transport, hardware safety review, monitoring, audit trails, operator approval, and incident response.

## 💻 Code Example

```python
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
```

This example does not deploy anything. It teaches a habit: turn release concerns into explicit checks before anyone can say "ship it."

## ⚠️ Common Mistakes

- Treating a local successful run as proof that a field update is safe.
- Updating every device at once before testing a small rollout group.
- Forgetting that offline devices may receive updates late or out of order.
- Logging raw device identifiers, exact locations, customer names, or credentials in release reports.
- Letting update logic control actuators without separate safety review.

## 💡 Reminder

Good deployment strategy is mostly disciplined thinking: know the artifact, know the target, limit the rollout, and know how to recover.

## 🧼 Clean-Code Lens

- Represent release facts as structured data instead of loose notes.
- Keep risk checks as small functions that are easy to test.
- Keep reports privacy-safe by default.
- Separate deployment planning from any future code that touches hardware or networks.

## 🧪 Practice Tasks

1. Add a `requires_manual_approval` field and warn when it is false for actuator changes.
2. Add a rule that rollout percentage must be `0` when there is no package hash yet.
3. Write three sample `ReleaseRiskInput` values: safe dry run, risky rollout, and invalid metadata.
4. Draft a short operator checklist for a release that changes sensor sampling behavior.

## ✅ Knowledge Check

1. Why is device deployment riskier than updating a local script?
2. What is the difference between a release and a rollout?
3. Why should rollback planning happen before deployment?
4. Why should reports avoid exact device identifiers and locations?
5. What extra review is needed when a release touches actuators?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: remote device, physical world, release package, rollout pacing, rollback, privacy, actuator safety
  WATCH: confusing local tests with production approval
END

PRACTICE
BEGIN
  CONSIDER: manual approval flag, package hash precondition, safe examples, operator checklist
  WATCH: adding live device IDs, hostnames, shell commands, or credentials
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: The Python Tutorial](https://docs.python.org/3.14/tutorial/index.html)
- [NIST Cybersecurity for IoT Program](https://www.nist.gov/itl/applied-cybersecurity/nist-cybersecurity-iot-program)

## 🧭 Takeaways

- Device releases need structured review because devices can be remote, constrained, offline, or physically risky.
- Rollout and rollback are separate parts of release strategy.
- Local simulations are valuable when they teach clear deployment gates without pretending to be production systems.
