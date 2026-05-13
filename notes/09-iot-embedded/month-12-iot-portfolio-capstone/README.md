# Month 12: IoT Portfolio Capstone

## 🎯 Month Goal

This month helps learners combine the IoT and Embedded realm into one portfolio-ready project: a **connected monitoring system** that reads simulated device events, validates data, buffers readings, applies lightweight device-side rules, writes privacy-safe status reports, and proves behavior with deterministic tests. The project stays local-only. It does not connect to hardware, brokers, cloud services, production networks, or real device fleets.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | End-to-end architecture | Explain how simulated device input, validation, buffering, monitoring, and reports fit together. |
| 2 | Device events and local pipelines | Normalize readings, reject unsafe data, and keep device-like identifiers fictional. |
| 3 | Monitoring, privacy, and reliability | Build bounded buffers, heartbeat checks, local alerts, and privacy-safe reports. |
| 4 | Tested portfolio capstone | Assemble and test a local connected monitoring system suitable for a README portfolio story. |

## 📚 Lessons

1. `01-connected-monitoring-system-architecture.md`
2. `02-simulated-device-events-and-normalization.md`
3. `03-local-pipelines-buffering-and-heartbeats.md`
4. `04-status-reports-alerts-and-privacy.md`
5. `05-testing-end-to-end-monitoring-with-fakes.md`
6. `06-connected-monitoring-system-capstone.md`

## 🧪 Capstone

Build a **connected monitoring system** that can:

- Load a local JSON file containing simulated device readings.
- Validate required fields, value ranges, units, timestamps, and fictional device labels.
- Normalize temperature units before monitoring.
- Store recent readings in bounded memory.
- Detect stale devices, invalid readings, and warning thresholds.
- Write a privacy-safe local report.
- Run deterministic `unittest` checks with fake readings and a fake clock.
- Explain what real production systems must add before touching hardware or networks.

## 🧼 Quality Gates

- Learner can describe a local IoT monitoring architecture without pretending it is production telemetry.
- Learner can keep hardware access, data validation, monitoring decisions, reporting, and tests separated.
- Learner can avoid unsafe patterns such as real credentials, broker URLs, exact locations, real device identifiers, unbounded loops, and hidden network behavior.
- Learner can test end-to-end monitoring behavior with fakes instead of devices.
- Learner can write portfolio notes that are honest about simulation boundaries and professional next steps.

## 🔗 Core References

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: collections](https://docs.python.org/3.14/library/collections.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [MQTT Version 5.0 standard](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
