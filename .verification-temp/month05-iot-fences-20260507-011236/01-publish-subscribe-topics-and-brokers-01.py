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