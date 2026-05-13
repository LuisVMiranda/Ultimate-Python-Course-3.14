# Testing End-To-End Monitoring With Fakes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test a local monitoring workflow without hardware or networks.
- Use fake events and fake time to make capstone tests deterministic.
- Verify accepted readings, rejected readings, warning status, stale status, and report output.
- Explain what hardware-in-the-loop tests add beyond unit tests.

## 🧠 Layman Explanation

Testing with fakes is like rehearsing a fire drill with a pretend alarm. You are not proving the entire building system, but you are proving that the team knows what steps should happen when a signal arrives.

> Key mental model: fake devices let you test decisions before real devices make mistakes expensive.

This lesson uses `unittest` because it is in the standard library and works well for a local course capstone.

## 🌍 Why This Matters

Hardware can be slow, expensive, unavailable, or risky to operate during early development. Professional teams still need confidence before connecting to devices. They use fakes, fixtures, simulators, staging hardware, and production monitoring at different layers of proof.

| Test type | What it proves | What it does not prove |
|---|---|---|
| Unit test | One function handles expected inputs | Real wiring or broker behavior |
| End-to-end fake test | Local workflow pieces fit together | Real network timing or power failures |
| Hardware-in-the-loop test | Code works with selected physical setup | Every field condition |
| Production monitoring | Real behavior over time | Correctness before deployment |

## 📚 Concept Walkthrough

A useful capstone test suite should include at least these scenarios:

1. Valid readings become accepted statuses.
2. Invalid readings are counted and explained.
3. Hot readings or low-battery readings become warnings.
4. Old readings become stale when checked against fake `now`.
5. Reports contain status summaries and avoid unsafe details.

The goal is not to test Python itself. The goal is to test your rules and boundaries.

## 💻 Code Example

```python
import unittest
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Reading:
    device_label: str
    timestamp: float
    temperature_c: float
    battery_percent: int | None = None


@dataclass
class Monitor:
    windows: dict[str, deque[Reading]] = field(default_factory=dict)

    def ingest(self, reading: Reading) -> None:
        self.windows.setdefault(reading.device_label, deque(maxlen=3)).append(reading)

    def state_for(self, label: str, now: float) -> str:
        readings = self.windows.get(label)
        if not readings:
            return "unknown"
        latest = readings[-1]
        if now - latest.timestamp > 30:
            return "stale"
        if latest.temperature_c >= 30 or (latest.battery_percent is not None and latest.battery_percent < 20):
            return "warning"
        return "ok"


def write_report(path: Path, states: dict[str, str]) -> None:
    lines = ["# Local Test Report", "This report uses fake devices only."]
    for label, state in sorted(states.items()):
        lines.append(f"- {label}: {state}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class MonitoringTests(unittest.TestCase):
    def test_recent_normal_reading_is_ok(self) -> None:
        monitor = Monitor()
        monitor.ingest(Reading("greenhouse-a", 10.0, 22.0, 80))
        self.assertEqual(monitor.state_for("greenhouse-a", now=15.0), "ok")

    def test_old_reading_is_stale(self) -> None:
        monitor = Monitor()
        monitor.ingest(Reading("freezer-demo", 10.0, 4.0, 95))
        self.assertEqual(monitor.state_for("freezer-demo", now=45.5), "stale")

    def test_low_battery_is_warning(self) -> None:
        monitor = Monitor()
        monitor.ingest(Reading("pump-demo", 20.0, 21.0, 12))
        self.assertEqual(monitor.state_for("pump-demo", now=21.0), "warning")

    def test_report_is_local_and_readable(self) -> None:
        report_path = Path("test-monitor-report.example.md")
        try:
            write_report(report_path, {"greenhouse-a": "ok", "freezer-demo": "stale"})
            text = report_path.read_text(encoding="utf-8")
            self.assertIn("fake devices only", text)
            self.assertNotIn("password", text.lower())
        finally:
            report_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
```

The tests do not use `time.sleep()`. They pass `now` directly. This makes them fast and reliable.

## ⚠️ Common Mistakes

- Calling tests "hardware tests" when no hardware is involved.
- Waiting in real time during tests.
- Testing only the happy path.
- Leaving report files behind after tests.
- Testing implementation details instead of observable behavior.

## 💡 Reminder

Fake-based tests are not less serious. They are serious about a smaller, clearer claim.

## 🧼 Clean-Code Lens

- Use small fixtures that show one behavior at a time.
- Keep fake labels fictional and safe.
- Clean up local report files after tests.
- Assert on states, counts, and report text rather than private internal variables.
- Name tests after the behavior they protect.

## 🧪 Practice Tasks

1. Add a test for a hot reading becoming `warning`.
2. Add a test for an unknown device.
3. Add a test that ensures the history length never exceeds 3.
4. Add a test that checks a report contains no exact room labels.
5. Write a short paragraph explaining which tests production hardware would still need.

## ✅ Knowledge Check

1. Why should time be injected into monitoring tests?
2. What does an end-to-end fake test prove?
3. What does an end-to-end fake test not prove?
4. Why should test report files be cleaned up?
5. Why are behavior-focused test names useful?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: no sleep, deterministic, fast, stable
END

CHECK 2
BEGIN
  CONSIDER: local workflow pieces, validation-to-status-to-report path
END

CHECK 3
BEGIN
  CONSIDER: hardware, radio, power, real broker, physical safety
END

CHECK 4
BEGIN
  CONSIDER: clean reruns, predictable workspace, privacy
END

CHECK 5
BEGIN
  CONSIDER: documentation, regression intent, code review clarity
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Fake devices are a professional testing layer, not a toy shortcut.
- Avoid real time and real side effects in beginner tests.
- Tests should state exactly what level of proof they provide.
