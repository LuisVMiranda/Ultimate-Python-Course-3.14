# Communication, Copying, and Pickle Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why most data crossing interpreter boundaries must be copied or serialized.
- Choose simple, copyable data shapes for worker inputs and outputs.
- Describe the security risk of unpickling untrusted data.
- Keep interpreter-worker examples local and privacy-aware.

## 🧠 Layman Explanation

Two locked rooms can communicate by passing notes through a slot. A short note with plain text is easy to pass. A giant messy binder full of sticky notes, private documents, and attached devices is hard or impossible to pass safely.

Interpreter workers need the same discipline. Most Python objects cannot be shared directly across interpreters. They need to be copied, serialized, or replaced with a small message that says only what the worker needs.

> Key mental model: message passing works best when the message is small, plain, and trusted.

## 🌍 Why This Matters

Python documentation explains that most objects passed between interpreters are copied with `pickle`, while some immutable built-in values can be shared or copied efficiently. That means worker boundaries are also serialization boundaries. Serialization affects performance, correctness, and security.

The most important security rule is simple: never unpickle untrusted data. `pickle` can execute code while loading malicious data. Even if your interpreter pool uses internal serialization, you should not design beginner projects around loading unknown pickle files from users, emails, websites, or shared folders.

| Data Shape | Boundary Fit | Reason |
|---|---|---|
| `str`, `int`, `float`, `bool`, `None` | Good | Simple built-in values. |
| Tuple of simple values | Good | Clear and usually copy-friendly. |
| Small dictionary of simple values | Often good | Useful for JSON-like messages. |
| Open file handle | Poor | OS resource, not a simple value. |
| Live database client | Poor | Connection state belongs outside worker messages. |
| Untrusted pickle bytes | Dangerous | Can execute malicious code when loaded. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Serialization | Turning an object into bytes or a transferable form. | Moves data across boundaries. |
| Picklable | Compatible with Python's `pickle` rules. | Required by several executor boundaries. |
| Copy cost | Time and memory spent moving data. | Can erase parallel speedups. |
| Trusted data | Data produced by code and storage you control. | Required before using pickle directly. |

## 💻 Code Example

This example uses JSON for practice messages because JSON is readable and safer for untrusted external data than pickle. It still teaches the boundary habit: send small plain messages.

```python
from __future__ import annotations

import json
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class WorkMessage:
    ticket_id: str
    priority: int
    text: str


def parse_work_message(raw_json: str) -> WorkMessage:
    data = json.loads(raw_json)
    ticket_id = str(data.get("ticket_id", "")).strip()
    text = str(data.get("text", "")).strip()
    priority = data.get("priority")

    if not ticket_id or not text:
        raise ValueError("ticket_id and text are required")
    if not isinstance(priority, int) or priority < 1 or priority > 5:
        raise ValueError("priority must be an integer from 1 to 5")

    return WorkMessage(ticket_id=ticket_id, priority=priority, text=text)


def summarize_message(message: WorkMessage) -> dict[str, object]:
    words = message.text.split()
    return {
        "ticket_id": message.ticket_id,
        "priority": message.priority,
        "word_count": len(words),
        "has_refund_keyword": "refund" in {word.lower().strip(".,!?") for word in words},
    }


def main() -> None:
    message = WorkMessage("TCK-100", 2, "Customer asks for refund status.")
    raw = json.dumps(asdict(message))
    parsed = parse_work_message(raw)
    print(summarize_message(parsed))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Passing huge records when the worker needs only three fields.
- Loading pickle data received from an untrusted source.
- Assuming serialization cost is free because the code looks short.
- Passing objects that hide file handles, sockets, locks, or clients.
- Logging raw customer messages when a summary would be enough.

## 💡 Reminder

For learner projects, prefer simple JSON-like messages and avoid direct pickle files unless the trust boundary is completely clear.

## 🧼 Clean-Code Lens

- Keep boundary messages small and documented.
- Validate data before workers spend CPU time.
- Return privacy-aware summaries instead of raw sensitive text.
- Use JSON for external data unless you have a strong reason not to.
- Treat pickle as a trusted-internal mechanism, not a public input format.

## 🧪 Practice Tasks

1. Add a `category` field and validate it against three allowed values.
2. Change `summarize_message()` so it returns only counts and flags, not the original text.
3. Add a test case for invalid JSON shape.
4. Estimate whether a worker needs the full text or only precomputed token counts.
5. Write a warning comment explaining why untrusted pickle files are unsafe.

## ✅ Knowledge Check

1. Why do interpreter boundaries often require copying or serialization?
2. What is the security problem with untrusted pickle data?
3. Why is JSON a good teaching format for external messages?
4. How can serialization overhead reduce the value of parallel workers?
5. Why should summaries avoid raw private text when possible?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: isolated state, pickle boundary, trusted data, copy overhead, privacy-aware summaries
  WATCH: never unpickle unknown files
END

PRACTICE
BEGIN
  ADD: category validation and invalid-shape tests
  REDUCE: raw text in outputs
  DOCUMENT: trust boundary
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: sharing objects between interpreters](https://docs.python.org/3.14/library/concurrent.interpreters.html#sharing-objects)
- [Official Python 3.14 documentation: `pickle` security warning](https://docs.python.org/3.14/library/pickle.html)
- [Official Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Interpreter communication is a boundary, not a shared-memory shortcut.
- Small plain messages make isolated workers easier to reason about.
- Pickle is powerful but unsafe for untrusted external data.
- Privacy-aware summaries are usually better worker outputs than raw records.
