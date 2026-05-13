# Month 01: Device Mental Models and Safe Loops

## 🎯 Month Goal

This month teaches learners how to think about Python programs that sit near devices, sensors, and physical systems without requiring real hardware. By the end, learners can simulate sensor readings, run a safe sampling loop, validate readings, write local logs, test deterministic behavior, and build a small simulated sensor logger.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Devices, sensors, simulation boundaries | Explain how software talks to hardware and why simulation comes first. |
| 2 | Safe loops, timing, validation | Sample readings without busy-waiting or trusting bad data. |
| 3 | Local logging and testable decisions | Store useful records and verify alert logic without hardware. |
| 4 | Capstone integration | Build a simulated sensor logger with tests and a safe local report. |

## 📚 Lessons

1. `01-device-thinking-and-simulation-boundaries.md`
2. `02-safe-sampling-loops-and-timing.md`
3. `03-sensor-readings-validation-and-calibration.md`
4. `04-local-logging-with-csv-and-jsonl.md`
5. `05-testing-device-logic-without-hardware.md`
6. `06-simulated-sensor-logger-capstone.md`

## 🧪 Capstone

Build a **simulated sensor logger** that can:

- Produce repeatable temperature and humidity readings.
- Validate sensor ranges before trusting records.
- Run a bounded sampling loop with a delay between samples.
- Write CSV and JSON Lines logs under a project-local output folder.
- Raise simple alerts for unsafe readings.
- Run deterministic tests without hardware.
- Avoid storing private absolute paths or real device identifiers.

## 🧼 Quality Gates

- Learner can explain the difference between a sensor, driver, reading, loop, log, and alert.
- Learner can separate hardware access from decision logic.
- Learner can avoid busy-wait loops and unbounded writes.
- Learner can validate readings before logging or acting.
- Learner can test device-like behavior with fake readers and clocks.
- Learner can keep local artifacts minimal, privacy-aware, and easy to delete.

## 🔗 Core References

- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: csv](https://docs.python.org/3.14/library/csv.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
