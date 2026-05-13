# QoS, Retain, and Delivery Tradeoffs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain MQTT QoS levels in beginner-friendly language.
- Describe retained messages and when they are risky.
- Simulate queued publish requests with retry limits.
- Choose delivery settings based on the meaning of the data.

## 🧠 Layman Explanation

MQTT delivery settings are like choosing how carefully to send a package. Some updates are fine if one is missed. Some must be acknowledged. Some are useful as the latest known state. More delivery assurance usually costs more traffic, more state, and more duplicate-handling work.

> Key mental model: QoS changes delivery behavior, but your application still needs validation, idempotency, and clear expectations.

## 🌍 Why This Matters

An environmental sensor that publishes every few seconds may tolerate occasional missed values. A safety-related alert may need stronger delivery behavior and a separate confirmation path. A retained "last known status" can help dashboards start quickly, but retained private or stale data can mislead operators.

| Setting | Plain meaning | Useful for | Watch out for |
|---|---|---|---|
| QoS 0 | Send once | Frequent non-critical telemetry | Message may be missed |
| QoS 1 | At least once | Important events | Subscriber may see duplicates |
| QoS 2 | Exactly once protocol flow | Rare high-value flows | More overhead and complexity |
| Retain | Broker stores latest message | Current status dashboards | Stale or private retained data |

## 📚 Concept Walkthrough

For beginner publisher design, think in three layers:

1. Message meaning: Is this periodic telemetry, an event, or a current state?
2. Delivery setting: Which QoS and retain behavior fit that meaning?
3. Application behavior: Can your subscriber handle duplicates, stale values, and missing samples?

This lesson uses a local queue simulation. A real Paho client has network loops and broker acknowledgements, but the same design questions apply before you connect.

## 💻 Code Example

```python
from collections import deque
from dataclasses import dataclass, field


@dataclass(frozen=True)
class PublishRequest:
    topic: str
    payload: str
    qos: int
    retain: bool
    attempts: int = 0


@dataclass
class BoundedPublishQueue:
    max_items: int
    items: deque[PublishRequest] = field(default_factory=deque)

    def add(self, request: PublishRequest) -> None:
        if request.qos not in {0, 1, 2}:
            raise ValueError("qos must be 0, 1, or 2")
        if len(self.items) >= self.max_items:
            raise OverflowError("publish queue is full")
        self.items.append(request)

    def pop_next(self) -> PublishRequest | None:
        if not self.items:
            return None
        return self.items.popleft()


@dataclass
class FakeMqttClient:
    online: bool
    sent: list[PublishRequest] = field(default_factory=list)

    def publish(self, request: PublishRequest) -> bool:
        if not self.online:
            return False
        self.sent.append(request)
        return True


def deliver_queue(queue: BoundedPublishQueue, client: FakeMqttClient, *, max_attempts: int) -> int:
    delivered = 0
    retry_later: list[PublishRequest] = []

    while (request := queue.pop_next()) is not None:
        if client.publish(request):
            delivered += 1
            continue
        next_request = PublishRequest(
            topic=request.topic,
            payload=request.payload,
            qos=request.qos,
            retain=request.retain,
            attempts=request.attempts + 1,
        )
        if next_request.attempts < max_attempts:
            retry_later.append(next_request)

    for request in retry_later:
        queue.add(request)

    return delivered


def main() -> None:
    queue = BoundedPublishQueue(max_items=3)
    queue.add(PublishRequest("site-a/zone-2/temperature", '{"value":22.8}', qos=1, retain=False))
    queue.add(PublishRequest("site-a/zone-2/status", '{"state":"ok"}', qos=1, retain=True))

    offline_client = FakeMqttClient(online=False)
    print(f"Delivered while offline: {deliver_queue(queue, offline_client, max_attempts=3)}")
    print(f"Queued for retry: {len(queue.items)}")

    online_client = FakeMqttClient(online=True)
    print(f"Delivered after reconnect: {deliver_queue(queue, online_client, max_attempts=3)}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Choosing QoS 2 because it sounds safest without understanding the overhead.
- Using retained messages for sensitive data or old emergency states.
- Ignoring duplicate handling when using QoS 1.
- Letting retry queues grow without a limit.

## 💡 Reminder

Delivery settings are tradeoffs. They do not remove the need for application-level checks, timestamps, duplicate handling, and safe queue limits.

## 🧼 Clean-Code Lens

- Represent publish requests as data, not loose tuples.
- Validate QoS values where requests are created.
- Keep retry limits explicit.
- Keep queue size bounded so an offline broker cannot consume unbounded memory.

## 🧪 Practice Tasks

1. Add a rule that retained messages are allowed only for `status` topics.
2. Add a `dropped_count` when retry attempts exceed the limit.
3. Add a timestamp field to the payload and explain how subscribers could detect stale retained data.
4. Write a short decision table for telemetry, alerts, and current state messages.

## ✅ Knowledge Check

1. What does QoS 0 mean in practical terms?
2. Why can QoS 1 require duplicate handling?
3. When can a retained message help a dashboard?
4. Why should retry queues be bounded?
5. What should application code still validate even when QoS is greater than zero?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: at-most-once, duplicate possibility, latest state, memory limit
  WATCH: treating QoS as payload validation or authorization
END

PRACTICE
BEGIN
  CONSIDER: topic rule, dropped counter, timestamp, message meaning
  WATCH: retaining stale sensitive state
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [OASIS MQTT Version 5.0 specification: QoS levels](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html#_Toc3901234)
- [Eclipse Paho MQTT Python Client documentation: Client network loop](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html)

## 🧭 Takeaways

- QoS, retain, and retry settings must match message meaning.
- More delivery assurance can introduce duplicate-handling and state-management work.
- Bounded queues protect small devices during broker outages.
