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