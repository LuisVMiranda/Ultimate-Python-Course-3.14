# 03 - Ports, Protocols, and Connection States

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain ports, protocols, and connection states in plain language.
- Recognize why port numbers are hints, not proof.
- Use `socket.getservbyport()` carefully for common service names.
- Build a local port labeler without opening network connections.
- Identify review-worthy connection states in fixture data.

## 🧠 Layman Explanation

If an IP address is a building address, a port is a door number. Different services commonly use different door numbers: web traffic often uses `443`, DNS often uses `53`, and SSH often uses `22`.

The door number is useful, but it is not a sworn statement. A service can run on an unusual port, and an unusual port can still be legitimate.

> Mental model: a port number suggests a question to ask, not a verdict to publish.

## 🌍 Why This Matters

Defenders use ports and states to review exposure. A listening service on `0.0.0.0:22` deserves a different question than a local-only development service on `127.0.0.1:8000`.

The `socket` module documents low-level networking primitives and service-name helpers. This lesson uses service-name lookup only. It does not create sockets, connect to hosts, or scan port ranges.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Review Question |
|---|---|---|
| TCP | Conversation-style protocol | Is the service expected to accept connections? |
| UDP | Message-style protocol | Is the service expected and documented? |
| Port | Door number for a service | Is this port approved for this host? |
| LISTEN | Waiting for inbound traffic | Is the listener bound to the right interface? |
| ESTABLISHED | Active conversation observed | Is the remote endpoint expected? |

Port names from the operating system are helpful for orientation. They are not enough for approval decisions because the actual application may differ.

## 💻 Code Example

```python
from __future__ import annotations

import socket
from dataclasses import dataclass


COMMON_APPROVED_PORTS = {22, 53, 80, 443, 5432}
REVIEW_STATES = {"LISTEN", "ESTABLISHED"}


@dataclass(frozen=True)
class PortReview:
    port: int
    protocol: str
    state: str
    service_hint: str
    review_label: str


def service_hint(port: int, protocol: str) -> str:
    try:
        return socket.getservbyport(port, protocol)
    except OSError:
        return "unknown"


def classify_port_state(port: int, protocol: str, state: str) -> PortReview:
    normalized_protocol = protocol.lower()
    normalized_state = state.upper()

    if normalized_protocol not in {"tcp", "udp"}:
        label = "unsupported_protocol"
    elif not 1 <= port <= 65535:
        label = "invalid_port"
    elif normalized_state not in REVIEW_STATES:
        label = "state_context_needed"
    elif port not in COMMON_APPROVED_PORTS:
        label = "unusual_port_review"
    else:
        label = "common_port_review"

    return PortReview(
        port=port,
        protocol=normalized_protocol,
        state=normalized_state,
        service_hint=service_hint(port, normalized_protocol) if 1 <= port <= 65535 else "invalid",
        review_label=label,
    )


samples = [
    (443, "tcp", "LISTEN"),
    (8443, "tcp", "LISTEN"),
    (53, "udp", "ESTABLISHED"),
    (70000, "tcp", "LISTEN"),
]

for sample in samples:
    print(classify_port_state(*sample))
```

This example reads local values and produces labels. It never tries to connect to a port.

## ⚠️ Common Mistakes

- Saying "port 443 means HTTPS is safe" without checking ownership and configuration.
- Calling every high-numbered port suspicious.
- Ignoring whether a listener is local-only, private, or public.
- Mixing TCP and UDP service names without checking protocol.
- Writing code that scans a range when the lesson only needs fixture parsing.

## 💡 Reminder

Port labels should help a reviewer ask better questions. They should not pretend to replace configuration review.

## 🧼 Clean-Code Lens

- Normalize protocol and state values at the boundary.
- Keep valid port ranges explicit.
- Handle unknown service names as ordinary data.
- Return a structured review object for testing.
- Keep active network behavior out of passive inventory code.

## 🧪 Practice Tasks

1. Add an `approved_ports` parameter instead of using the module-level set.
2. Add a label for `LISTEN` on port `0` as invalid.
3. Add a fixture row for a development service on port `8000`.
4. Write a short report sentence that describes an unusual port without accusing anyone.

## ✅ Knowledge Check

1. Why is a port number only a hint?
2. What is the difference between TCP and UDP at a beginner level?
3. Why does this lesson use `socket.getservbyport()` but not `socket.connect()`?
4. Why should unknown service names be handled without crashing?
5. What extra context is needed before approving a listening service?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: service may differ, configuration matters, owner context
END

CHECK 2
BEGIN
  CONSIDER: stream conversation, datagram message, different behavior
END

CHECK 3
BEGIN
  CONSIDER: passive lookup, no network traffic, authorization
END

CHECK 4
BEGIN
  CONSIDER: uncommon ports, platform differences, review label
END

CHECK 5
BEGIN
  CONSIDER: owner, purpose, bind address, environment, firewall
END
```

## 🔗 Resources

- [Python 3.14 `socket`](https://docs.python.org/3.14/library/socket.html)
- [Python 3.14 `ipaddress`](https://docs.python.org/3.14/library/ipaddress.html)
- [IANA Service Name and Transport Protocol Port Number Registry](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml)

## 🧭 Takeaways

- Ports, protocols, and states give useful clues for defenders.
- A passive inventory tool should not quietly become a scanner.
- Neutral review labels are more professional than dramatic conclusions.
