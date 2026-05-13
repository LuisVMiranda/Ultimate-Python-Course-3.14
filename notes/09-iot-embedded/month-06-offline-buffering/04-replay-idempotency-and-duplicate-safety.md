# Replay, Idempotency, and Duplicate Safety

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why replay can create duplicate sends.
- Use idempotency keys in a simulated network boundary.
- Design replay behavior that is safer after partial failure.
- Identify what idempotency does and does not prove.

## 🧠 Layman Explanation

Imagine mailing the same form twice because you did not receive a confirmation the first time. If the office uses a unique form number, it can say, "We already processed this one." That unique number is the idea behind an idempotency key.

> Key mental model: replay should let the receiver recognize repeated work without counting it twice.

## 🌍 Why This Matters

Networks can fail after a server receives a message but before the device receives the acknowledgement. From the device's point of view, the send failed. From the server's point of view, the data may already exist. Replay must be designed for that awkward middle.

| Failure moment | Device sees | Receiver may have done |
|---|---|---|
| Before send | Failure | Nothing |
| During send | Unknown | Maybe nothing, maybe accepted |
| After accept, before acknowledgement | Failure | Accepted record |
| During replay | Success or duplicate | Detect key and ignore duplicate |

## 📚 Concept Walkthrough

An idempotency key is a stable unique label for one logical reading. It should not be a real serial number or secret. In a production system, the server would store accepted keys for a defined retention period. In this lesson, a fake receiver keeps a set of accepted keys.

## 💻 Code Example

```python
import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ReplayRecord:
    idempotency_key: str
    payload: str


@dataclass(frozen=True)
class ReceiverResult:
    accepted: bool
    duplicate: bool
    reason: str


@dataclass
class FakeReceiver:
    accepted_keys: set[str] = field(default_factory=set)
    stored_payloads: list[str] = field(default_factory=list)

    def receive(self, record: ReplayRecord) -> ReceiverResult:
        if not record.idempotency_key.startswith("demo-"):
            return ReceiverResult(False, False, "unsafe or missing idempotency key")
        try:
            json.loads(record.payload)
        except json.JSONDecodeError:
            return ReceiverResult(False, False, "payload is not valid JSON")

        if record.idempotency_key in self.accepted_keys:
            return ReceiverResult(True, True, "duplicate ignored safely")

        self.accepted_keys.add(record.idempotency_key)
        self.stored_payloads.append(record.payload)
        return ReceiverResult(True, False, "accepted new record")


def replay(records: list[ReplayRecord], receiver: FakeReceiver) -> dict[str, int]:
    summary = {"accepted": 0, "duplicates": 0, "rejected": 0}
    for record in records:
        result = receiver.receive(record)
        if result.duplicate:
            summary["duplicates"] += 1
        elif result.accepted:
            summary["accepted"] += 1
        else:
            summary["rejected"] += 1
    return summary


def demo() -> None:
    payload = json.dumps({"sensor_kind": "temperature", "value": 22.9, "unit": "celsius"})
    records = [
        ReplayRecord("demo-reading-001", payload),
        ReplayRecord("demo-reading-001", payload),
        ReplayRecord("real-serial-123", payload),
    ]
    receiver = FakeReceiver()
    print(replay(records, receiver))
    print(f"stored payloads={len(receiver.stored_payloads)}")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Generating a new idempotency key every time the same record is retried.
- Using private identifiers as keys.
- Thinking idempotency replaces authentication, authorization, validation, or encryption.
- Keeping duplicate tracking forever without a retention policy.
- Treating duplicate detection as proof that the reading is correct.

## 💡 Reminder

The same logical reading needs the same idempotency key across retries.

## 🧼 Clean-Code Lens

- Keep receiver behavior behind a small boundary.
- Validate the key and payload before accepting the record.
- Report duplicates separately from new accepts.
- Document how long accepted keys should be remembered in real systems.

## 🧪 Practice Tasks

1. Add a `rejected_reasons` list to the replay summary.
2. Add a second valid reading with a different idempotency key.
3. Explain why `demo-reading-001` is safer than a real serial number.
4. Draft a server-side rule for how long accepted keys should be kept.

## ✅ Knowledge Check

1. What problem does an idempotency key solve during replay?
2. Why should the retry keep the same key?
3. Why is duplicate detection not the same as data validation?
4. What privacy risk appears if real serial numbers become keys?
5. What production decision is missing from the fake receiver?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: partial failure, stable key, validation, private identifiers, retention
  WATCH: treating idempotency as security
END

PRACTICE
BEGIN
  CONSIDER: reason list, unique logical reading, demo labels, retention window
  WATCH: changing keys on retry
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: set types](https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset)

## 🧭 Takeaways

- Replay can duplicate work when acknowledgements are uncertain.
- Idempotency keys let a receiver recognize repeated logical records.
- Idempotency improves replay safety but does not replace security or validation.
