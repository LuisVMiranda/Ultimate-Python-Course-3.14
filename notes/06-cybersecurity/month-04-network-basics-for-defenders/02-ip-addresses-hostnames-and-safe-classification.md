# 02 - IP Addresses, Hostnames, and Safe Classification

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain IP addresses and hostnames in beginner-friendly language.
- Classify IPv4 and IPv6 addresses with `ipaddress`.
- Avoid unsafe assumptions about hostnames and DNS.
- Build a small endpoint classifier without contacting the network.
- Handle invalid endpoint text safely.

## 🧠 Layman Explanation

An IP address is like a delivery coordinate for a computer. A hostname is like a contact name that may point to one or more coordinates. The name is easier for humans, but the address is what network software eventually uses.

For defensive inventory work, you often do not need to call the network at all. You can classify the text you already have.

> Mental model: classify the label on the map before deciding whether to visit the place.

## 🌍 Why This Matters

Connection reports often include a mix of private addresses, public addresses, loopback addresses, and hostnames. A security reviewer needs to distinguish "internal service," "local-only service," "documentation example address," and "public destination" without creating extra traffic.

Python's `ipaddress` module is useful because it understands IPv4 and IPv6 address objects. The `socket` module can resolve names, but resolution may depend on DNS and system configuration. In beginner defensive tools, avoid DNS lookups unless the task explicitly requires and authorizes them.

## 📚 Concept Walkthrough

| Value | Plain Meaning | Defensive Meaning |
|---|---|---|
| `127.0.0.1` | This machine talking to itself | Usually local-only, but still verify purpose |
| `10.0.0.5` | Private network address | Internal address; report carefully |
| `203.0.113.10` | Documentation example public range | Good for lessons and fixtures |
| `2001:db8::10` | Documentation example IPv6 range | Good for IPv6 examples |
| `api.example.com` | Hostname | Do not assume its current IP without resolution scope |

Use documentation ranges such as `203.0.113.0/24`, `198.51.100.0/24`, and `2001:db8::/32` in lessons. They are reserved for examples and avoid pointing learners at real targets.

## 💻 Code Example

```python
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
```

The classifier does not resolve hostnames. It labels the text, keeps uncertainty visible, and avoids creating network traffic.

## ⚠️ Common Mistakes

- Assuming every non-private address is hostile.
- Resolving hostnames during a report without permission.
- Forgetting IPv6 and writing validators that only accept dots.
- Treating documentation addresses as live targets.
- Using string prefixes instead of `ipaddress` for address classification.

## 💡 Reminder

When a defensive tool can answer a question from local text, do not add live network behavior just because a library makes it possible.

## 🧼 Clean-Code Lens

- Use `ipaddress.ip_address()` instead of hand-written IP parsing.
- Return structured labels rather than printing inside classification functions.
- Preserve the original text only when the report truly needs it.
- Treat hostnames as operational data and avoid broad disclosure.
- Make invalid input a normal result, not a crash.

## 🧪 Practice Tasks

1. Add a `version` field that records IPv4, IPv6, or not applicable.
2. Add a branch for multicast addresses using the appropriate `ipaddress` property.
3. Change the hostname rule so labels longer than 253 characters are invalid.
4. Create three sample endpoints that should be safe in a tutorial fixture.

## ✅ Knowledge Check

1. Why is `ipaddress` safer than checking whether a string starts with `10.`?
2. Why should beginner tools avoid DNS resolution by default?
3. What is the difference between an IP address and a hostname?
4. Why are documentation address ranges useful in course material?
5. How should a report describe a hostname that has not been resolved?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: IPv6, special ranges, parser correctness
END

CHECK 2
BEGIN
  CONSIDER: network traffic, changing DNS, authorization scope
END

CHECK 3
BEGIN
  CONSIDER: coordinate, human-readable label, possible multiple addresses
END

CHECK 4
BEGIN
  CONSIDER: no real target, safe examples, repeatable lessons
END

CHECK 5
BEGIN
  CONSIDER: needs owner context, not resolved, avoid certainty
END
```

## 🔗 Resources

- [Python 3.14 `ipaddress`](https://docs.python.org/3.14/library/ipaddress.html)
- [Python 3.14 `socket`](https://docs.python.org/3.14/library/socket.html)
- [IANA IPv4 Special-Purpose Address Registry](https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry.xhtml)

## 🧭 Takeaways

- IP classification can be done safely from local text.
- Hostnames require caution because resolution is a live, context-dependent action.
- Good defensive reports label uncertainty instead of hiding it.
