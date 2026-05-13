from __future__ import annotations

import ipaddress
from dataclasses import dataclass


@dataclass(frozen=True)
class EndpointLabel:
    raw: str
    kind: str
    privacy: str
    review_note: str


def classify_endpoint_text(raw: str) -> EndpointLabel:
    text = raw.strip()
    if not text:
        return EndpointLabel(raw, "invalid", "unknown", "blank endpoint")

    try:
        address = ipaddress.ip_address(text)
    except ValueError:
        if all(part and part.replace("-", "").isalnum() for part in text.split(".")):
            return EndpointLabel(text, "hostname", "operational", "hostname needs owner context")
        return EndpointLabel(text, "invalid", "unknown", "not an IP address or simple hostname")

    if address.is_loopback:
        return EndpointLabel(str(address), "ip", "local", "loopback address")
    if address.is_private:
        return EndpointLabel(str(address), "ip", "internal", "private or non-global address")
    if address.is_global:
        return EndpointLabel(str(address), "ip", "public", "publicly routable address")
    return EndpointLabel(str(address), "ip", "special", "reserved or special-purpose address")


samples = ["127.0.0.1", "10.1.2.3", "203.0.113.10", "2001:db8::5", "api.example.com", "../bad"]

for sample in samples:
    print(classify_endpoint_text(sample))
