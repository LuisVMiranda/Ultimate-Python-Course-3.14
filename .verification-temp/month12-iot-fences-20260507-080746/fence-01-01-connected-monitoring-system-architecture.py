from dataclasses import dataclass


@dataclass(frozen=True)
class MonitoringLayer:
    name: str
    responsibility: str
    production_gap: str


def build_architecture() -> list[MonitoringLayer]:
    return [
        MonitoringLayer("input", "load simulated local readings", "real device adapter and authenticated transport"),
        MonitoringLayer("validation", "reject malformed or unsafe readings", "schema versioning and fleet policy"),
        MonitoringLayer("normalization", "convert accepted readings into one unit", "device calibration records"),
        MonitoringLayer("monitoring", "classify recent readings and stale devices", "alert routing and operator workflow"),
        MonitoringLayer("reporting", "write privacy-safe local summaries", "secure dashboards and audit logs"),
        MonitoringLayer("testing", "prove behavior with fakes", "hardware-in-the-loop and staging tests"),
    ]


def describe_architecture(layers: list[MonitoringLayer]) -> str:
    lines = ["Connected monitoring system architecture:"]
    for index, layer in enumerate(layers, start=1):
        lines.append(f"{index}. {layer.name}: {layer.responsibility} (production gap: {layer.production_gap})")
    return "\n".join(lines)


def main() -> None:
    print(describe_architecture(build_architecture()))


if __name__ == "__main__":
    main()
