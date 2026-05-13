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