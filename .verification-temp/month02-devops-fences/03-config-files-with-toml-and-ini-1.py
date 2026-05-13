from __future__ import annotations

import configparser
import tomllib
from dataclasses import dataclass, replace
from typing import Any, Mapping


@dataclass(frozen=True)
class FileConfig:
    service_name: str = "inventory-api"
    port: int = 8080
    log_level: str = "INFO"


def from_toml_text(text: str, base: FileConfig = FileConfig()) -> FileConfig:
    parsed: dict[str, Any] = tomllib.loads(text)
    service = parsed.get("service", {})
    return replace(
        base,
        service_name=str(service.get("name", base.service_name)),
        port=int(service.get("port", base.port)),
        log_level=str(service.get("log_level", base.log_level)).upper(),
    )


def from_ini_text(text: str, base: FileConfig = FileConfig()) -> FileConfig:
    parser = configparser.ConfigParser()
    parser.read_string(text)
    section: Mapping[str, str] = parser["service"] if parser.has_section("service") else {}
    return replace(
        base,
        service_name=section.get("name", base.service_name),
        port=int(section.get("port", str(base.port))),
        log_level=section.get("log_level", base.log_level).upper(),
    )


if __name__ == "__main__":
    toml_config = """
    [service]
    name = "billing-worker"
    port = 9000
    log_level = "debug"
    """

    ini_config = """
    [service]
    name = reporting-worker
    port = 9100
    log_level = warning
    """

    print(from_toml_text(toml_config))
    print(from_ini_text(ini_config))
