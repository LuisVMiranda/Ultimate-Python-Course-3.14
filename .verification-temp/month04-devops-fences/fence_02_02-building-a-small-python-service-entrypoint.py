from __future__ import annotations

from dataclasses import dataclass
from http import HTTPStatus
import json
import os
import unittest


@dataclass(frozen=True)
class ServiceConfig:
    service_name: str
    host: str
    port: int
    environment: str


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    content_type: str
    body: bytes


def parse_port(value: str) -> int:
    try:
        port = int(value)
    except ValueError as exc:
        raise ValueError("APP_PORT must be an integer") from exc
    if not 1024 <= port <= 65535:
        raise ValueError("APP_PORT must be between 1024 and 65535")
    return port


def load_config(environ: dict[str, str] | None = None) -> ServiceConfig:
    source = os.environ if environ is None else environ
    name = source.get("APP_NAME", "container-health-service").strip()
    environment = source.get("APP_ENV", "local").strip()
    host = source.get("APP_HOST", "0.0.0.0").strip()
    port = parse_port(source.get("APP_PORT", "8000"))
    if not name:
        raise ValueError("APP_NAME cannot be empty")
    if environment not in {"local", "test", "staging", "production"}:
        raise ValueError("APP_ENV must be local, test, staging, or production")
    return ServiceConfig(name, host, port, environment)


def build_response(path: str, config: ServiceConfig) -> Response:
    if path == "/health":
        payload = {
            "status": "ok",
            "service": config.service_name,
            "environment": config.environment,
        }
        return Response(HTTPStatus.OK, "application/json", json.dumps(payload).encode("utf-8"))
    if path == "/":
        message = f"{config.service_name} is running\n"
        return Response(HTTPStatus.OK, "text/plain; charset=utf-8", message.encode("utf-8"))
    return Response(HTTPStatus.NOT_FOUND, "text/plain; charset=utf-8", b"not found\n")


class ServiceEntrypointTests(unittest.TestCase):
    def test_config_reads_safe_defaults(self) -> None:
        config = load_config({})
        self.assertEqual(config.port, 8000)
        self.assertEqual(config.environment, "local")

    def test_invalid_port_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            load_config({"APP_PORT": "80"})

    def test_health_response_has_no_secret_fields(self) -> None:
        config = load_config({"APP_NAME": "orders-api", "APP_ENV": "test", "APP_PORT": "8080"})
        response = build_response("/health", config)
        payload = json.loads(response.body.decode("utf-8"))
        self.assertEqual(response.status, HTTPStatus.OK)
        self.assertEqual(payload["service"], "orders-api")
        self.assertNotIn("token", payload)

    def test_unknown_path_returns_not_found(self) -> None:
        config = load_config({})
        self.assertEqual(build_response("/missing", config).status, HTTPStatus.NOT_FOUND)


if __name__ == "__main__":
    unittest.main()