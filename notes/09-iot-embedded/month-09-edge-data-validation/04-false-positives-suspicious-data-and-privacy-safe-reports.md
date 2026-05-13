# False Positives, Suspicious Data, and Privacy-Safe Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain false positives in edge monitoring.
- Record suspicious readings without overreacting.
- Build a local report that omits private device details.
- Separate report evidence from secrets, locations, and network identifiers.

## 🧠 Layman Explanation

A false positive is a false alarm. The device saw something that looked wrong, but the world was actually okay. Good systems do not ignore false positives, but they also do not let every strange value create panic.

> Key mental model: suspicious data deserves evidence and review, not automatic drama.

## 🌍 Why This Matters

Edge systems often run in physical spaces: homes, labs, factories, classrooms, clinics, and farms. Reports can accidentally reveal device names, room locations, network addresses, or behavior patterns. A professional report gives enough detail to debug the filter while protecting people and systems.

| Report field | Safe version | Avoid |
|---|---|---|
| Device reference | `demo-device` or anonymous group | Real serial number |
| Location | `simulation-zone` | Exact room or address |
| Network | `not included` | Broker URL or IP address |
| Credential | `not included` | Tokens, passwords, certificate paths |
| Reading evidence | counts and reasons | Raw private operational history |

## 📚 Concept Walkthrough

The report in this lesson counts accepted, suspicious, anomalous, and rejected readings. It keeps reasons, but it does not include exact private identifiers. That makes it useful for learning and debugging while staying safe by default.

## 💻 Code Example

```python
import json
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path


class Status(StrEnum):
    ACCEPTED = "accepted"
    SUSPICIOUS = "suspicious"
    ANOMALOUS = "anomalous"
    REJECTED = "rejected"


@dataclass(frozen=True)
class ReadingDecision:
    status: Status
    reason: str


@dataclass
class PrivacySafeReport:
    device_label: str = "demo-device"
    location_label: str = "simulation-zone"
    counts: dict[str, int] = field(default_factory=lambda: {status.value: 0 for status in Status})
    reasons: list[str] = field(default_factory=list)
    privacy_note: str = "No real device IDs, exact locations, broker URLs, serial ports, IP addresses, or credentials are included."

    def add(self, decision: ReadingDecision) -> None:
        self.counts[decision.status.value] += 1
        if decision.reason not in self.reasons:
            self.reasons.append(decision.reason)


def classify_for_report(value: float, *, low: float, high: float, warning_high: float) -> ReadingDecision:
    if not low <= value <= high:
        return ReadingDecision(Status.REJECTED, "outside allowed range")
    if value >= warning_high:
        return ReadingDecision(Status.SUSPICIOUS, "near upper operating limit")
    return ReadingDecision(Status.ACCEPTED, "inside normal range")


def write_privacy_safe_report(report: PrivacySafeReport, path: Path) -> Path:
    if path.is_absolute():
        raise ValueError("use a relative report path in this local lesson")

    lower_path = str(path).lower()
    banned_fragments = ["password", "secret", "token", "mqtt://", "serial", "real-device", "home-address"]
    if any(fragment in lower_path for fragment in banned_fragments):
        raise ValueError("report path contains sensitive-looking text")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return path


def demo() -> None:
    report = PrivacySafeReport()
    for value in [21.0, 24.0, 78.0, 120.0]:
        report.add(classify_for_report(value, low=-40.0, high=85.0, warning_high=75.0))

    output = write_privacy_safe_report(report, Path(".verification-temp/iot-month09-report/report.json"))
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Treating suspicious data as proof that the physical world is unsafe.
- Hiding all reasons and making reports impossible to debug.
- Including real device IDs, exact locations, broker URLs, or credentials in reports.
- Writing reports to absolute paths in beginner examples.

## 💡 Reminder

The report should help you understand the filter, not leak the system it came from.

## 🧼 Clean-Code Lens

- Use a report object instead of appending random dictionaries.
- Keep report paths relative in local demos.
- Store counts and reasons separately.
- Block sensitive-looking report paths before writing.

## 🧪 Practice Tasks

1. Add a `review_required` count for suspicious and anomalous readings.
2. Add a report field that records the filter version.
3. Add a blocked path test for a filename containing `token`.
4. Explain what report details would be safe to share in a portfolio README.

## ✅ Knowledge Check

1. What is a false positive?
2. Why should suspicious data be reported differently from rejected data?
3. Which report fields intentionally avoid real-world details?
4. Why does the writer reject absolute paths?
5. What should a privacy-safe report still preserve?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: false alarm, possible versus impossible, anonymized labels, local path boundary, counts and reasons
  WATCH: leaking identifiers while trying to debug
END

PRACTICE
BEGIN
  CONSIDER: derived count, version string, banned filename fragment, portfolio-safe summary
  WATCH: adding secrets or real locations
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- False positives are expected in monitoring systems.
- Reports should preserve evidence without exposing private system details.
- Privacy-safe defaults are easier to keep than privacy cleanup after the fact.
