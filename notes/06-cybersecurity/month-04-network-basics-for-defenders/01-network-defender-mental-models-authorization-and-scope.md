# 01 - Network Defender Mental Models, Authorization, and Scope

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a network connection in everyday language.
- Describe the difference between authorized inventory review and unauthorized probing.
- Identify sensitive fields in network records.
- Build a small classifier for passive connection evidence.
- Write neutral review language for network findings.

## 🧠 Layman Explanation

A network connection is like a delivery route between two desks. One desk offers or requests something, the other desk responds, and the route uses a numbered door called a port.

Defensive cybersecurity does not begin by knocking on every door in a building. It begins by reading records you are allowed to review and asking careful questions.

> Mental model: a connection inventory is a map of observed doors, not permission to test every door.

## 🌍 Why This Matters

Security teams often review connection inventories to understand which services are exposed, which systems talk to outside addresses, and which entries need ownership review. Developers also use connection records to debug deployments, reverse proxies, databases, and background workers.

The dangerous shortcut is to confuse "learning networking" with scanning random systems. This course keeps the work defensive: approved local fixture files, no live probing, no guessing credentials, and no claims beyond the evidence.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Defensive Habit |
|---|---|---|
| Endpoint | One side of a connection | Treat hostnames and IPs as sensitive operational data |
| Port | Numbered door for a service | Explain likely service, then verify with owner context |
| Protocol | Rules used to communicate | Keep TCP, UDP, and ICMP meanings separate |
| Listener | Local service waiting for traffic | Review whether it should be exposed |
| Authorization | Permission to inspect records | Work only with approved inventories and fixtures |

Passive review means reading records that already exist. Active scanning means sending network traffic to test targets. This month teaches passive review first because it is safer for beginners and easier to audit.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NetworkObservation:
    source: str
    destination: str
    protocol: str
    evidence_type: str


def classify_observation(observation: NetworkObservation) -> str:
    if observation.evidence_type != "approved_inventory":
        return "out_of_scope"
    if observation.protocol not in {"tcp", "udp"}:
        return "needs_protocol_review"
    if observation.destination.endswith(":0"):
        return "invalid_port_review"
    return "reviewable_inventory_item"


records = [
    NetworkObservation("web-01", "203.0.113.10:443", "tcp", "approved_inventory"),
    NetworkObservation("laptop-07", "198.51.100.20:0", "tcp", "approved_inventory"),
    NetworkObservation("unknown", "example.com:443", "icmp", "approved_inventory"),
    NetworkObservation("web-01", "203.0.113.20:22", "tcp", "unauthorized_scan"),
]

for record in records:
    print(record.destination, classify_observation(record))
```

The example classifies evidence before interpreting it. The key question is not "Is this scary?" The first question is "Are we allowed to review this record?"

## ⚠️ Common Mistakes

- Treating a port number as proof of what the service actually does.
- Running scans before confirming written authorization and scope.
- Copying full internal hostnames into broad reports.
- Calling a public IP address "malicious" without evidence.
- Mixing TCP, UDP, DNS, and HTTP vocabulary as if they are interchangeable.

## 💡 Reminder

In defensive work, scope is a safety feature. It protects people, systems, and the credibility of your report.

## 🧼 Clean-Code Lens

- Model observations as structured data instead of loose strings.
- Keep authorization checks near data intake.
- Use neutral labels such as `needs_review` and `out_of_scope`.
- Separate evidence classification from final reporting.
- Avoid functions that secretly contact the network.

## 🧪 Practice Tasks

1. Add an `owner` field and classify blank owners as `needs_owner_review`.
2. Add a `source_file` field so the report can explain where each observation came from.
3. Write three neutral phrases for a public listener that needs business review.
4. List five questions you would ask before reviewing a workplace connection inventory.

## ✅ Knowledge Check

1. What is the difference between passive inventory review and active scanning?
2. Why is authorization part of the technical design, not just paperwork?
3. Why should a learner avoid calling an endpoint malicious based only on a port?
4. Which fields in a connection inventory may be sensitive?
5. Why should code separate collection, classification, and reporting?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: existing records, no packets sent, scanning sends traffic
END

CHECK 2
BEGIN
  CONSIDER: scope, legal boundary, data handling, safe defaults
END

CHECK 3
BEGIN
  CONSIDER: service can differ, context matters, evidence limits
END

CHECK 4
BEGIN
  CONSIDER: hostnames, IPs, ports, owners, purpose, environment
END

CHECK 5
BEGIN
  CONSIDER: testability, audit trail, privacy, smaller functions
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `socket`](https://docs.python.org/3.14/library/socket.html)
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## 🧭 Takeaways

- Network records are evidence, not automatic conclusions.
- Beginners should practice with approved local inventories before touching live networks.
- Good defensive tools make scope, evidence, and uncertainty visible.
