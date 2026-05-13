# Deployment Mental Models and Runtime Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain deployment in plain language.
- Identify what a Python web service needs from its runtime environment.
- Separate application code from deployment configuration.
- Describe why local success is not the same as production readiness.
- Write a small runtime contract object for a web service.

## 🧠 Layman Explanation

Running a web app on your laptop is like cooking in your own kitchen. You know where the tools are, the stove is familiar, and you can fix mistakes quietly. Deployment is like cooking in a restaurant kitchen while customers are waiting. The recipe still matters, but now the room, timing, safety checks, staff handoffs, and cleanup matter too.

> Key mental model: deployment is not just "copy the code"; it is proving the code can run correctly in a specific environment.

A deployed service needs more than Python files. It needs a host, port, configuration, secrets, logs, storage, health checks, permissions, and a repeatable startup command.

## 🌍 Why This Matters

Many beginner projects work only because the developer's laptop quietly supplies everything: a known folder, a manually created database, a visible terminal, a secret copied into a file, or a server command remembered from yesterday.

Professional web services must be understandable by another developer, a CI system, or a deployment platform. That means the app should state what it needs and fail early when something important is missing.

## 📚 Concept Walkthrough

| Runtime Contract | Meaning | Deployment Question |
|---|---|---|
| Host and port | Where the process listens for requests. | Can the platform route traffic to it? |
| Environment name | Local, test, staging, or production. | Should debug behavior be enabled? |
| Secret key | Private value for signing or authentication. | Is it provided outside source code? |
| Database path or URL | Where persistent data lives. | Is storage writable and backed up? |
| Log destination | Where events are sent. | Can operators diagnose failures? |
| Health endpoints | URLs that report service status. | Should traffic be sent to this process? |
| Startup command | How the service starts. | Can someone repeat it without guessing? |

Deployment is easier when code reads these values from a clear boundary instead of scattering assumptions across handlers.

## 💻 Code Example

This example models a runtime contract without starting a server yet.

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RuntimeContract:
    environment: str
    host: str
    port: int
    data_dir: Path
    log_level: str


def validate_contract(contract: RuntimeContract) -> list[str]:
    problems: list[str] = []

    if contract.environment not in {"local", "test", "staging", "production"}:
        problems.append("environment must be local, test, staging, or production")

    if not 1 <= contract.port <= 65535:
        problems.append("port must be between 1 and 65535")

    if contract.host == "0.0.0.0" and contract.environment == "local":
        problems.append("local runs should bind to 127.0.0.1 unless you need network access")

    if contract.log_level not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
        problems.append("log_level must be DEBUG, INFO, WARNING, or ERROR")

    if not contract.data_dir.is_absolute():
        problems.append("data_dir should be absolute so deployment does not depend on cwd")

    return problems


def example_contract() -> RuntimeContract:
    return RuntimeContract(
        environment="staging",
        host="127.0.0.1",
        port=8080,
        data_dir=Path("C:/tmp/status-service").resolve(),
        log_level="INFO",
    )


if __name__ == "__main__":
    issues = validate_contract(example_contract())
    if issues:
        for issue in issues:
            print(f"CONFIG ERROR: {issue}")
    else:
        print("runtime contract is valid")
```

The contract gives your application a single place to check whether the runtime is ready enough to continue.

## ⚠️ Common Mistakes

- Treating "it runs on my machine" as deployment proof.
- Hard-coding ports, paths, and secrets inside route handlers.
- Leaving debug behavior enabled in production.
- Assuming the current working directory is always the project root.
- Starting a service before validating required configuration.

## 💡 Reminder

Deployment starts with explicit assumptions. If the app needs something, name it and validate it.

## 🧼 Clean-Code Lens

- Put runtime settings in one small object.
- Validate settings before starting request handling.
- Keep route handlers unaware of environment variable names.
- Prefer absolute paths for deployment-sensitive files.
- Make startup errors specific enough for another developer to fix.

## 🧪 Practice Tasks

1. List five runtime assumptions from a previous web lesson.
2. Add `secret_key_present: bool` to the runtime contract.
3. Add a rule that production must not use `DEBUG` logging.
4. Write a startup checklist for a deployable notes API.
5. Explain which assumptions belong in documentation and which should be checked by code.

## ✅ Knowledge Check

1. What is deployment in practical terms?
2. Why is a runtime contract useful?
3. Why should route handlers avoid reading environment variables directly?
4. What is risky about relying on the current working directory?
5. Why should a service fail early when required configuration is missing?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: host, port, env, data path, log level, secret, startup command
  WATCH: hard-coded values, debug in production, hidden cwd assumption
END

KNOWLEDGE CHECK
BEGIN
  USE: environment proof, explicit needs, configuration boundary, absolute paths, fast failure
END
```

## 🔗 Resources

- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python `http.server` documentation](https://docs.python.org/3.14/library/http.server.html)

## 🧭 Takeaways

- Deployment is an operational contract, not a file-copy step.
- Configuration should be explicit and validated.
- Local success does not prove deployed readiness.
- A small runtime contract helps keep assumptions visible.
