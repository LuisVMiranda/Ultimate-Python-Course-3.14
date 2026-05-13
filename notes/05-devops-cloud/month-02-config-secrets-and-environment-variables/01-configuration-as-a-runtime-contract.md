# Configuration As A Runtime Contract

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain configuration in everyday language.
- Separate code behavior from deployment-specific settings.
- Model a small service configuration with clear defaults.
- Identify which settings are safe to show and which require redaction.
- Describe why DevOps tools should make startup assumptions visible.

## 🧠 Layman Explanation

Configuration is the set of knobs a program reads before it starts doing real work. The code says what the program can do. The configuration says how this specific run should behave.

For example, the same service code might run on a developer laptop, in CI, in staging, and in production. The code should not be edited every time the port, log level, timeout, or feature flag changes.

> Key mental model: code is the machine; configuration is the setup sheet for today's environment.

## 🌍 Why This Matters

DevOps and cloud work is full of small differences between environments. A missing environment variable, wrong port, debug flag, or secret name can break a deployment just as surely as a syntax error.

Professional configuration design makes those differences explicit. It also prevents a dangerous habit: hard-coding real credentials, hostnames, or production-only assumptions into source code.

This lesson uses the DevOps and Cloud Agent for runtime usefulness, the Cybersecurity Agent for secret boundaries, the Testing and Quality Agent for validation habits, and the Proofreading Agent for beginner-friendly explanation.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Setting | A value that changes how the app runs | `PORT=8080`, `LOG_LEVEL=INFO` |
| Default | A safe value used when nothing else is supplied | local timeout of 5 seconds |
| Required value | A value the app cannot safely guess | service name or secret reference |
| Secret | A value that grants access or proves identity | API token, password, private key |
| Startup contract | The list of values required before work begins | config validation report |

Good configuration answers three questions:

| Question | Good Answer | Risky Answer |
|---|---|---|
| Where does this value come from? | defaults, file, or environment | "some global variable" |
| Can this value be printed? | yes, no, or redacted | "probably" |
| What happens if it is missing? | clear startup error | late runtime failure |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class ServiceConfig:
    service_name: str
    port: int
    log_level: str
    timeout_seconds: float
    debug: bool


DEFAULT_CONFIG = ServiceConfig(
    service_name="inventory-api",
    port=8080,
    log_level="INFO",
    timeout_seconds=5.0,
    debug=False,
)


def with_local_development_defaults(config: ServiceConfig) -> ServiceConfig:
    return replace(config, log_level="DEBUG", timeout_seconds=2.0, debug=True)


def public_summary(config: ServiceConfig) -> dict[str, str]:
    return {
        "service": config.service_name,
        "port": str(config.port),
        "log_level": config.log_level,
        "timeout_seconds": str(config.timeout_seconds),
        "debug": str(config.debug),
    }


if __name__ == "__main__":
    local_config = with_local_development_defaults(DEFAULT_CONFIG)
    for key, value in public_summary(local_config).items():
        print(f"{key}: {value}")
```

The example has no real secrets yet. That is intentional. Start by separating safe operational settings from code. Add secret handling only when the contract is clear.

## ⚠️ Common Mistakes

- Treating every setting as a string until the program fails later.
- Hard-coding production hostnames or tokens inside source files.
- Printing a full configuration object before deciding which fields are sensitive.
- Making local development defaults accidentally override production settings.
- Hiding required values behind vague fallback defaults.

## 💡 Reminder

Configuration should make a run understandable before the service starts.

## 🧼 Clean-Code Lens

- Use a small data structure for known settings.
- Keep default values boring and safe.
- Convert strings to real types near the boundary.
- Keep public summaries separate from internal configuration objects.
- Avoid global mutation when one run needs a different configuration.

## 🧪 Practice Tasks

1. Add a `workers` setting and decide its safe local default.
2. Add a `public_base_url` setting and explain why it should not be guessed in production.
3. Write a `for_ci_defaults()` helper that keeps `debug=False`.
4. Mark which fields in the config are safe to print.
5. Write a short startup message using only `public_summary()`.

## ✅ Knowledge Check

1. What is the difference between code and configuration?
2. Why is a default useful for `timeout_seconds` but risky for a production secret?
3. Why should a public summary be separate from the full config object?
4. What could go wrong if `debug=True` is hard-coded?
5. Why should required values fail during startup instead of during the first request?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: runtime setup, explicit defaults, safe summary, required values
  WATCH: hard-coded production facts, debug leakage, hidden fallback
  REVIEW: which values are safe to print and which are startup blockers
END
```

## 🔗 Resources

- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)

## 🧭 Takeaways

- Configuration describes how one run should behave.
- A startup contract makes operational assumptions visible.
- Safe defaults help local development, but required production values should fail clearly when missing.
