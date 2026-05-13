# Credentials, Broker Config, and Privacy Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why broker configuration and credentials are security-sensitive.
- Load non-secret broker settings from a local JSON file.
- Keep passwords out of code examples, reports, and public artifacts.
- Identify what must be reviewed before connecting to a real MQTT broker.

## 🧠 Layman Explanation

Connecting to a broker is like opening a door into a building. The address tells you where the building is. The username and password prove who you are. Neither belongs in screenshots, public repositories, tutorial reports, or casual logs.

> Key mental model: configuration tells the program where to go; secrets prove identity and must be handled separately and carefully.

## 🌍 Why This Matters

IoT projects often begin as prototypes and later become connected systems. If early examples teach hard-coded broker URLs, passwords, and device IDs, learners may accidentally publish secrets or create devices that are difficult to rotate, audit, or disable.

| Item | Safe beginner treatment | What not to do |
|---|---|---|
| Broker host | Use a placeholder or local lab name | Publish a private hostname |
| Port | Validate expected range | Accept any string blindly |
| Client ID | Use a non-identifying demo ID | Include serial number or username |
| Password | Read from protected runtime channel later | Store in lesson code or reports |
| TLS | Treat as required for real remote brokers | Claim plaintext is production-safe |

## 📚 Concept Walkthrough

This lesson keeps the example offline. It reads a broker configuration file that contains only non-secret values. The code validates the shape and writes a sanitized report. A real system would add a secret manager, environment-specific certificate handling, broker access control, and operational monitoring.

## 💻 Code Example

```python
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class BrokerConfig:
    host_label: str
    port: int
    client_id: str
    use_tls: bool
    topic_prefix: str


def load_broker_config(path: Path) -> BrokerConfig:
    data = json.loads(path.read_text(encoding="utf-8"))
    config = BrokerConfig(
        host_label=str(data["host_label"]),
        port=int(data["port"]),
        client_id=str(data["client_id"]),
        use_tls=bool(data["use_tls"]),
        topic_prefix=str(data["topic_prefix"]),
    )
    validate_config(config)
    return config


def validate_config(config: BrokerConfig) -> None:
    if "." in config.host_label or ":" in config.host_label:
        raise ValueError("use a non-sensitive host label in beginner reports")
    if not 1 <= config.port <= 65535:
        raise ValueError("port must be in TCP port range")
    if len(config.client_id) > 40 or any(word in config.client_id.lower() for word in ["serial", "user"]):
        raise ValueError("client_id appears too identifying for a public lesson artifact")
    if "password" in config.topic_prefix.lower() or "secret" in config.topic_prefix.lower():
        raise ValueError("topic prefix must not mention secrets")


def write_sanitized_report(config: BrokerConfig, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "broker": {
            "host_label": config.host_label,
            "port": config.port,
            "client_id": config.client_id,
            "use_tls": config.use_tls,
            "topic_prefix": config.topic_prefix,
        },
        "omitted": ["username", "password", "certificate_paths", "real_hostname"],
        "privacy_note": "This report contains demo configuration only, not broker credentials.",
    }
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return output_path


def main() -> None:
    config_path = Path(".verification-temp/iot-month05-config/demo-config.json")
    report_path = Path(".verification-temp/iot-month05-config/sanitized-report.json")
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(
        json.dumps(
            {
                "host_label": "training-broker",
                "port": 8883,
                "client_id": "sensor-publisher-demo",
                "use_tls": True,
                "topic_prefix": "site-a/zone-2",
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    config = load_broker_config(config_path)
    write_sanitized_report(config, report_path)
    print(asdict(config))
    print(f"Wrote sanitized report to {report_path}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Hard-coding passwords in Python files.
- Printing broker credentials during debugging.
- Treating a public test broker as a safe place for private data.
- Logging real device identifiers in portfolio reports.
- Assuming TLS alone fixes weak passwords or broad broker permissions.

## 💡 Reminder

Secrets must not appear in lesson code, demo reports, screenshots, commits, or learner portfolio artifacts.

## 🧼 Clean-Code Lens

- Separate non-secret configuration from secret loading.
- Validate configuration before connecting.
- Keep reports sanitized by design.
- Use placeholders in lessons when real broker details are not required.

## 🧪 Practice Tasks

1. Add a `keepalive_seconds` field and validate a safe range.
2. Add a `sanitize_client_id()` function for public reports.
3. Add a checklist for rotating a leaked broker password.
4. Explain why a future real client should require TLS for remote brokers.

## ✅ Knowledge Check

1. Which broker settings can be stored in a beginner demo config?
2. Why should credentials be excluded from reports?
3. What is risky about putting a real hostname in a public artifact?
4. Why does TLS not replace broker authentication and authorization?
5. What should be reviewed before connecting this lesson code to a real broker?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: non-secret settings, secret omission, hostname privacy, TLS limits
  WATCH: confusing encryption with permission design
END

PRACTICE
BEGIN
  CONSIDER: range validation, masking, rotation steps, remote broker policy
  WATCH: writing real passwords to disk
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: ssl](https://docs.python.org/3.14/library/ssl.html)
- [Eclipse Paho MQTT Python Client documentation: TLS and authentication options](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html)

## 🧭 Takeaways

- Broker configuration and credentials are different kinds of data.
- Public course artifacts should use sanitized labels, not real broker details.
- Real MQTT connections need credential, TLS, permission, and logging review.
