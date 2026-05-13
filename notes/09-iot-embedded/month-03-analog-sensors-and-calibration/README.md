# Month 03: Analog Sensors and Calibration

## 🎯 Month Goal

This month teaches learners how to reason about analog-style sensor values before connecting real hardware. By the end, learners can model raw ADC counts, convert them into voltages and temperatures, apply calibration, smooth noisy readings, set safe thresholds, test the logic without hardware, and build a simulated temperature monitor capstone.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Analog readings and ADC mental models | Explain why sensors can return ranges instead of simple on/off states. |
| 2 | Conversion formulas | Convert raw counts into voltage and temperature-like values. |
| 3 | Calibration and smoothing | Apply offset, scale, and rolling averages without hiding bad data. |
| 4 | Monitoring and tests | Build a tested local temperature monitor that writes a privacy-safe report. |

## 📚 Lessons

1. `01-analog-signals-and-adc-mental-models.md`
2. `02-converting-raw-counts-to-voltage-and-temperature.md`
3. `03-calibration-offset-scale-and-smoothing.md`
4. `04-thresholds-alerts-and-bad-readings.md`
5. `05-testing-analog-sensor-logic-without-hardware.md`
6. `06-temperature-monitor-capstone.md`

## 🧪 Capstone

Build a **temperature monitor** that can:

- Read simulated analog counts from a repeatable source.
- Validate ADC ranges before conversion.
- Convert counts to voltage and then to Celsius.
- Apply calibration offset and scale.
- Smooth recent readings with a rolling window.
- Classify readings into normal, cold, hot, and invalid statuses.
- Write a small local JSON report without absolute paths or device identifiers.
- Run deterministic `unittest` checks without hardware.

## 🧼 Quality Gates

- Learner can explain analog values as ranges, not binary states.
- Learner can separate raw readings, conversion, calibration, smoothing, and alert decisions.
- Learner can reject impossible sensor values before using them.
- Learner can test conversion and threshold logic with simulated samples.
- Learner can explain why calibration improves estimates but does not prove hardware safety.
- Learner can describe what must be checked before connecting a real sensor.

## 🔗 Core References

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: statistics](https://docs.python.org/3.14/library/statistics.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

