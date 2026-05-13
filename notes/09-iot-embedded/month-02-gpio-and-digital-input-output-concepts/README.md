# Month 02: GPIO and Digital Input/Output Concepts

## 🎯 Month Goal

This month teaches learners how to reason about GPIO-style digital input and output without touching real hardware yet. By the end, learners can model pins, button states, LED states, pull resistors, safe defaults, debounce timing, event handling, deterministic tests, and a simulated button and LED controller.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Digital signals and GPIO mental models | Explain high/low signals, pins, input, output, and why simulation comes first. |
| 2 | Safe pin configuration | Model pin modes, pull resistors, active-high/active-low behavior, and safe startup defaults. |
| 3 | Button and LED behavior | Debounce noisy input and drive visible feedback without mixing hardware and rules. |
| 4 | Testable controller integration | Build and test a simulated button and LED controller capstone. |

## 📚 Lessons

1. `01-digital-signals-and-gpio-mental-models.md`
2. `02-pin-modes-pull-resistors-and-safe-defaults.md`
3. `03-button-input-debounce-and-events.md`
4. `04-led-output-state-and-feedback-patterns.md`
5. `05-testing-digital-io-with-simulated-pins.md`
6. `06-button-and-led-controller-capstone.md`

## 🧪 Capstone

Build a **button and LED controller** that can:

- Represent digital pin states with clear enums.
- Treat button wiring as active-high or active-low instead of guessing.
- Apply safe output defaults before running a control loop.
- Debounce button input with a fake clock in tests.
- Drive LED feedback from button events.
- Produce a small local privacy-safe simulation report.
- Run deterministic `unittest` checks without GPIO hardware.

## 🧼 Quality Gates

- Learner can explain digital high and low in plain language.
- Learner can separate pin configuration from control decisions.
- Learner can describe pull-up and pull-down resistors as default-state helpers.
- Learner can debounce noisy button transitions without busy-waiting.
- Learner can test button and LED logic with simulated pins.
- Learner can explain what must be rechecked before connecting real hardware.

## 🔗 Core References

- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)

