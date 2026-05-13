# Publish/Subscribe, Topics, and Brokers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain MQTT publish/subscribe messaging in everyday language.
- Describe the roles of clients, brokers, topics, publishers, and subscribers.
- Build a small simulated broker that routes messages by topic.
- Identify why simulation is safer than starting with a live network broker.

## 🧠 Layman Explanation

MQTT works like a shared mailroom for devices. A sensor does not need to know who reads its messages. It drops a labeled message at the broker, and the broker gives copies to subscribers interested in that label.

> Key mental model: MQTT decouples who sends data from who receives it, but the broker becomes an important trust and reliability boundary.

## 🌍 Why This Matters

Small devices often have limited power, memory, and network stability. MQTT is popular in IoT because a device can publish compact messages to a broker, while dashboards, storage systems, alert workers, or support tools subscribe separately.

| MQTT idea | Plain meaning | Professional concern |
|---|---|---|
| Client | A program connected to the broker | Must have a safe identity and timeout behavior |
| Broker | Message router | Must be secured, monitored, and configured |
| Topic | Message label such as `lab/room-1/temperature` | Can leak private location or device details |
| Publisher | Client that sends messages | Must validate data before sending |
| Subscriber | Client that receives matching topics | Must handle duplicates, missing data, and bad payloads |

## 📚 Concept Walkthrough

The basic MQTT flow is:

1. A client connects to a broker.
2. A subscriber asks for one or more topic filters.
3. A publisher sends a payload to a topic.
4. The broker forwards matching messages to subscribers.

In this course month, the first implementation is simulated. That keeps the lesson local-only and lets you test your topic and payload rules before handling broker URLs, certificates, passwords, or network failures.

## 💻 Code Example

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Message:
    topic: str
    payload: str


@dataclass
class FakeBroker:
    subscriptions: dict[str, list[str]] = field(default_factory=dict)
    inboxes: dict[str, list[Message]] = field(default_factory=dict)

    def subscribe(self, client_id: str, topic: str) -> None:
        if not client_id.strip():
            raise ValueError("client_id is required")
        if not topic.strip() or "#" in topic or "+" in topic:
            raise ValueError("this beginner broker accepts exact topics only")
        self.subscriptions.setdefault(topic, []).append(client_id)
        self.inboxes.setdefault(client_id, [])

    def publish(self, topic: str, payload: str) -> int:
        if not topic.strip():
            raise ValueError("topic is required")
        delivered = 0
        for client_id in self.subscriptions.get(topic, []):
            self.inboxes.setdefault(client_id, []).append(Message(topic, payload))
            delivered += 1
        return delivered

    def read_inbox(self, client_id: str) -> list[Message]:
        messages = list(self.inboxes.get(client_id, []))
        self.inboxes[client_id] = []
        return messages


def main() -> None:
    broker = FakeBroker()
    topic = "lab/greenhouse/temperature"
    broker.subscribe("dashboard", topic)

    delivered = broker.publish(topic, "temperature_c=22.5")
    messages = broker.read_inbox("dashboard")

    print(f"Delivered messages: {delivered}")
    for message in messages:
        print(f"{message.topic}: {message.payload}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating MQTT as direct communication between two devices.
- Putting real room names, serial numbers, usernames, or customer identifiers into topics.
- Assuming a published message was useful just because the broker accepted it.
- Testing only with a public broker before the payload and topic rules are clear.

## 💡 Reminder

A broker routes messages; it does not automatically make your data correct, private, or safe.

## 🧼 Clean-Code Lens

- Keep topic construction in a small function instead of scattering string literals.
- Validate topics before publishing.
- Keep broker access behind a small adapter so tests can use a fake broker.
- Do not log raw private topic names in portfolio reports.

## 🧪 Practice Tasks

1. Add a second subscriber named `archive`.
2. Try publishing to a topic with no subscribers and explain the result.
3. Add a `validate_topic()` function that rejects empty topic segments.
4. Write a short note explaining why this fake broker does not prove a real broker is secure.

## ✅ Knowledge Check

1. What role does the broker play in MQTT-style messaging?
2. Why does a publisher not need to know every subscriber?
3. What kind of private information can leak through topic names?
4. Why is a fake broker useful before using a real network broker?
5. What does successful publish delivery still not prove?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: broker routing, decoupling, topic privacy, simulation boundary
  WATCH: confusing accepted message with correct application data
END

PRACTICE
BEGIN
  CONSIDER: multiple inboxes, zero delivery count, topic segment validation
  WATCH: claiming simulation proves broker security
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: dictionary types](https://docs.python.org/3.14/library/stdtypes.html#mapping-types-dict)
- [OASIS MQTT Version 5.0 specification](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
- [Eclipse Paho MQTT Python Client documentation](https://eclipse.dev/paho/files/paho.mqtt.python/html/index.html)

## 🧭 Takeaways

- MQTT uses a broker to route topic-labeled messages.
- Topic design is a privacy and maintainability decision.
- Local simulation lets you test message rules before adding network risk.
