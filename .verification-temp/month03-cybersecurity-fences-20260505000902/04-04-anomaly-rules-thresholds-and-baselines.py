from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class AuthEvent:
    timestamp: datetime
    event: str
    user: str
    source: str
    reason: str


@dataclass(frozen=True)
class Anomaly:
    rule: str
    subject: str
    count: int
    threshold: int
    message: str


def find_auth_anomalies(
    events: list[AuthEvent],
    *,
    user_failure_threshold: int = 3,
    source_user_threshold: int = 3,
) -> list[Anomaly]:
    failures_by_user: Counter[str] = Counter()
    users_by_source: dict[str, set[str]] = defaultdict(set)

    for event in events:
        if event.event != "login_failed":
            continue
        failures_by_user[event.user] += 1
        users_by_source[event.source].add(event.user)

    anomalies: list[Anomaly] = []
    for user, count in sorted(failures_by_user.items()):
        if count >= user_failure_threshold:
            anomalies.append(
                Anomaly(
                    "user_failure_threshold",
                    user,
                    count,
                    user_failure_threshold,
                    "repeated failures for one account; review before concluding intent",
                )
            )

    for source, users in sorted(users_by_source.items()):
        if len(users) >= source_user_threshold:
            anomalies.append(
                Anomaly(
                    "source_many_users",
                    source,
                    len(users),
                    source_user_threshold,
                    "one source touched many users; could be shared infrastructure or probing",
                )
            )
    return anomalies


events = [
    AuthEvent(datetime(2026, 5, 5, 8, 0, tzinfo=timezone.utc), "login_failed", "ana", "203.0.113.10", "bad_password"),
    AuthEvent(datetime(2026, 5, 5, 8, 1, tzinfo=timezone.utc), "login_failed", "ana", "203.0.113.10", "bad_password"),
    AuthEvent(datetime(2026, 5, 5, 8, 2, tzinfo=timezone.utc), "login_failed", "ana", "203.0.113.10", "bad_password"),
    AuthEvent(datetime(2026, 5, 5, 8, 3, tzinfo=timezone.utc), "login_failed", "bruno", "203.0.113.10", "bad_password"),
    AuthEvent(datetime(2026, 5, 5, 8, 4, tzinfo=timezone.utc), "login_failed", "carla", "203.0.113.10", "bad_password"),
]

for anomaly in find_auth_anomalies(events):
    print(anomaly)
