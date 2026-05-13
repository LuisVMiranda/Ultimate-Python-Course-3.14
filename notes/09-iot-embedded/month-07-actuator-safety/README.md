# Month 07: Actuator Safety

## 🎯 Month Goal

This month teaches learners how to design software that controls simulated actuators without normalizing unsafe habits. By the end, learners can explain fail-safe defaults, relay state models, interlocks, manual overrides, watchdog timing, command timeouts, deterministic tests, and privacy-safe reports, then build a safe relay controller design capstone that never touches real hardware by default.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Actuator risk and fail-safe thinking | Explain why outputs that move, heat, pump, unlock, or energize need stricter software boundaries. |
| 2 | Relay state models and defaults | Model relay commands as explicit states instead of loose booleans. |
| 3 | Interlocks and overrides | Require preconditions, cooldowns, and human-visible override states before simulated activation. |
| 4 | Tested controller capstone | Build and test a simulated safe relay controller with reports and no hardware access. |

## 📚 Lessons

1. `01-actuator-risk-and-fail-safe-thinking.md`
2. `02-relay-state-models-and-safe-defaults.md`
3. `03-interlocks-debounce-and-manual-overrides.md`
4. `04-timing-watchdogs-and-command-timeouts.md`
5. `05-testing-actuator-logic-without-hardware.md`
6. `06-safe-relay-controller-design-capstone.md`

## 🧪 Capstone

Build a **safe relay controller design** that can:

- Represent relay output states with clear enums.
- Default every output to a simulated safe-off state.
- Validate operator commands before they can request activation.
- Enforce interlocks, cooldowns, and timeout windows.
- Record rejected commands without exposing real locations or equipment identifiers.
- Write a local privacy-safe safety report.
- Run deterministic `unittest` checks without hardware, network access, or shell commands.

## 🧼 Quality Gates

- Learner can explain why actuator code has higher safety stakes than passive sensor logging.
- Learner can separate command parsing, safety policy, relay state, timing, reporting, and hardware adapters.
- Learner can model fail-safe behavior explicitly rather than relying on comments.
- Learner can test interlocks, cooldowns, stale commands, and safe shutdown behavior with fake clocks and simulated relays.
- Learner can explain what a qualified hardware review must cover before real GPIO, relay boards, motors, locks, heaters, pumps, or mains-voltage equipment are involved.

## 🔗 Core References

- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
