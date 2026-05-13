# Month 08: Power and Performance Constraints

## 🎯 Month Goal

This month teaches learners how to design simulated IoT programs that respect battery life, CPU time, memory limits, and sampling pace. By the end, learners can explain duty cycles, sleep intervals, bounded buffers, battery-aware configuration, fake-clock tests, and low-duty-cycle monitoring without touching real hardware by default.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Power budgets and duty cycles | Estimate why always-on loops drain constrained devices. |
| 2 | Sampling and sleep windows | Schedule useful work without busy waiting. |
| 3 | Efficient local processing | Keep recent readings bounded and avoid unnecessary storage. |
| 4 | Tested monitor capstone | Build and test a simulated low-duty-cycle monitor with privacy-safe reports. |

## 📚 Lessons

1. `01-power-budgets-and-duty-cycle-mental-models.md`
2. `02-sampling-intervals-sleep-and-work-windows.md`
3. `03-efficient-local-processing-and-bounded-memory.md`
4. `04-battery-aware-configuration-and-safe-defaults.md`
5. `05-testing-power-sensitive-logic-with-fake-clocks.md`
6. `06-low-duty-cycle-monitor-capstone.md`

## 🧪 Capstone

Build a **low-duty-cycle monitor** that can:

- Validate power and sampling configuration.
- Decide when a simulated device should wake, sample, process, report, and rest.
- Keep only bounded recent readings in memory.
- Estimate battery drain from work time and sleep time.
- Use fake clocks for deterministic timing tests.
- Write a local privacy-safe report with no real device identifiers, locations, broker URLs, or credentials.
- Run deterministic `unittest` checks without hardware, network access, or shell commands.

## 🧼 Quality Gates

- Learner can explain duty cycle in plain language.
- Learner can avoid busy waits and unbounded in-memory history.
- Learner can separate scheduling, sampling, summarizing, reporting, and hardware adapters.
- Learner can test timing behavior with fake clocks instead of real sleeps.
- Learner can explain why simulated power estimates are planning tools, not guaranteed battery-life promises.

## 🔗 Core References

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: collections](https://docs.python.org/3.14/library/collections.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
