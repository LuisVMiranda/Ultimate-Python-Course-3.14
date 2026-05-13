# Month 09: Edge Data Validation

## 🎯 Month Goal

This month teaches learners how to validate sensor data near the device before bad readings spread into dashboards, alerts, databases, or automated decisions. By the end, learners can design a simulation-only sensor anomaly filter that checks schemas, units, ranges, rolling baselines, false positives, privacy-safe reports, and deterministic tests without touching real hardware by default.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Edge validation mental models | Explain why devices should reject impossible data early. |
| 2 | Ranges, units, and contracts | Normalize raw messages into trusted records. |
| 3 | Anomaly windows and false positives | Compare readings against recent local behavior. |
| 4 | Tested anomaly-filter capstone | Build and test a privacy-aware sensor anomaly filter. |

## 📚 Lessons

1. `01-edge-validation-mental-models.md`
2. `02-ranges-units-and-schema-contracts.md`
3. `03-rolling-windows-baselines-and-anomaly-rules.md`
4. `04-false-positives-suspicious-data-and-privacy-safe-reports.md`
5. `05-testing-sensor-filters-without-hardware.md`
6. `06-sensor-anomaly-filter-capstone.md`

## 🧪 Capstone

Build a **sensor anomaly filter** that can:

- Accept simulated sensor messages.
- Validate required fields, units, and safe numeric ranges.
- Track a bounded rolling baseline per sensor kind.
- Classify readings as accepted, suspicious, rejected, or anomalous.
- Keep privacy-safe local reports without real device identifiers, locations, broker URLs, credentials, or serial ports.
- Run deterministic `unittest` checks without hardware, network access, shell commands, or live package downloads.

## 🧼 Quality Gates

- Learner can explain the difference between invalid data and unusual-but-possible data.
- Learner can separate parsing, validation, anomaly rules, reporting, and future hardware adapters.
- Learner can keep recent windows bounded for constrained devices.
- Learner can write tests for range boundaries, bad schemas, rolling baselines, and report privacy.
- Learner can explain why edge filtering reduces noise but does not replace downstream monitoring or physical calibration.

## 🔗 Core References

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: statistics](https://docs.python.org/3.14/library/statistics.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
