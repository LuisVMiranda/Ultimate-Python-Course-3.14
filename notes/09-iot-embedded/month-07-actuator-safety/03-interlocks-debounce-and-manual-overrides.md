# Interlocks, Debounce, And Manual Overrides

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain interlocks, debounce, and manual overrides in beginner-friendly language.
- Build a simulated safety policy that blocks activation unless required conditions are true.
- Model a manual override as a visible state, not a hidden shortcut.
- Avoid busy waiting while checking command timing.

## 🧠 Layman Explanation

An interlock is like a checklist item that must be true before action. Debounce is like ignoring repeated button chatter until the signal settles. A manual override is not a secret back door; it is a clear, recorded mode that should make the system more cautious, not less.

> Key mental model: safety checks should be gates that commands pass through, not notes that people promise to remember.

## 🌍 Why This Matters

Actuator software often depends on multiple conditions: a cover is closed, a stop button is not pressed, a command is fresh, a cooldown has passed, and a trained person has placed the device into a controlled mode. These conditions belong in code that can be tested.

| Safety feature | Plain meaning | Example in this course |
|---|---|---|
| Interlock | Required condition | `cover_closed` must be true |
| Debounce | Ignore rapid chatter | Button changes must be stable |
| Cooldown | Minimum time between actions | Wait before another ON request |
| Manual override | Visible human-controlled mode | Block automatic ON commands |
| Rejection reason | Explain blocked action | `"cooldown active"` |

## 📚 Concept Walkthrough

The example below uses a fake clock value instead of `time.sleep()`. That keeps the lesson testable. Real devices often need nonblocking event loops, hardware interrupts, or framework-specific scheduling, but this month stays at the policy layer.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyInputs:
    cover_closed: bool
    emergency_stop_pressed: bool
    manual_override_enabled: bool
    last_command_at: float
    now: float


@dataclass(frozen=True)
class PolicyResult:
    allowed: bool
    reason: str


def debounce_allows_change(last_change_at: float, now: float, *, debounce_seconds: float) -> bool:
    if debounce_seconds < 0:
        raise ValueError("debounce_seconds cannot be negative")
    return now - last_change_at >= debounce_seconds


def evaluate_interlocks(inputs: SafetyInputs, *, cooldown_seconds: float) -> PolicyResult:
    if cooldown_seconds < 0:
        raise ValueError("cooldown_seconds cannot be negative")
    if inputs.emergency_stop_pressed:
        return PolicyResult(False, "emergency stop is pressed")
    if not inputs.cover_closed:
        return PolicyResult(False, "cover interlock is open")
    if inputs.manual_override_enabled:
        return PolicyResult(False, "manual override blocks automatic activation")
    if inputs.now - inputs.last_command_at < cooldown_seconds:
        return PolicyResult(False, "cooldown active")
    return PolicyResult(True, "all simulated interlocks passed")


demo_inputs = [
    SafetyInputs(True, False, False, 10.0, 20.0),
    SafetyInputs(False, False, False, 10.0, 20.0),
    SafetyInputs(True, True, False, 10.0, 20.0),
    SafetyInputs(True, False, True, 10.0, 20.0),
]

for item in demo_inputs:
    result = evaluate_interlocks(item, cooldown_seconds=5.0)
    print(result.allowed, result.reason)

print("debounced:", debounce_allows_change(12.0, 12.3, debounce_seconds=0.25))
```

## ⚠️ Common Mistakes

- Letting manual override bypass every safety condition.
- Using `sleep()` as the only way to handle timing in logic that should be testable.
- Treating emergency-stop and cover-open states as warnings instead of blockers.
- Forgetting to record why a command was rejected.
- Using real operator names or equipment locations in safety reports.

## 💡 Reminder

Manual override should be more visible and more controlled than normal mode.

## 🧼 Clean-Code Lens

- Keep safety inputs in a dataclass so tests can build exact scenarios.
- Use fake timestamps in policy code instead of waiting in tests.
- Return structured policy results instead of printing inside safety functions.
- Prefer explicit negative checks for high-risk blockers such as emergency stop and open interlock.

## 🧪 Practice Tasks

1. Add a `maintenance_key_inserted` input and require it when manual override is enabled.
2. Add a test case where cooldown blocks activation.
3. Change debounce settings and predict which button changes should be ignored.
4. Write a short report sentence that explains a rejected command without naming real equipment.

## ✅ Knowledge Check

1. What is an interlock?
2. Why is debounce useful for button-like signals?
3. Why should manual override be a visible state?
4. Why does the example use fake timestamps?
5. Which conditions block activation immediately?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: required condition, signal chatter, recorded mode, testable timing, emergency stop and cover
  WATCH: treating override as permission to ignore safety
END

PRACTICE
BEGIN
  CONSIDER: dataclass field, cooldown branch, debounce interval, privacy-safe reason
  WATCH: adding sleep-based tests or real operator identities
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Interlocks turn safety assumptions into executable gates.
- Debounce and cooldown timing should be testable without real waiting.
- Manual override should be recorded and constrained, not hidden.
