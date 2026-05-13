# Month 06: Offline Buffering

## 🎯 Month Goal

This month teaches learners how device software can keep collecting useful readings when the network is unavailable, then replay those readings safely when connectivity returns. By the end, learners can explain offline-first behavior, durable local buffers, bounded queues, retry pacing, replay safety, idempotency keys, privacy-aware reports, and deterministic tests, then build a network-resilient logger capstone.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Offline-first mental models | Explain why devices need local buffering and clear failure states. |
| 2 | Durable records | Store validated readings in JSON Lines files without leaking private identifiers. |
| 3 | Retry and replay behavior | Apply queue bounds, retry delays, and idempotency keys deliberately. |
| 4 | Tested logger capstone | Build and test a simulated network-resilient logger. |

## 📚 Lessons

1. `01-offline-first-device-logging-mental-models.md`
2. `02-durable-local-buffers-with-json-lines.md`
3. `03-bounded-queues-retry-pacing-and-backoff.md`
4. `04-replay-idempotency-and-duplicate-safety.md`
5. `05-testing-offline-buffers-with-fake-networks.md`
6. `06-network-resilient-logger-capstone.md`

## 🧪 Capstone

Build a **network-resilient logger** that can:

- Accept simulated sensor readings.
- Validate values before buffering or sending.
- Store unsent readings in a local JSON Lines buffer.
- Use bounded replay attempts when the network returns.
- Include idempotency keys so duplicate sends are safe.
- Keep queue sizes and retry pacing explicit.
- Write a local privacy-safe report.
- Run deterministic `unittest` checks without hardware or network access.

## 🧼 Quality Gates

- Learner can explain why offline buffering is reliability work, not a way to ignore network failures.
- Learner can separate sensor validation, durable storage, network sending, replay, and reporting.
- Learner can keep buffers bounded so a disconnected device does not fill storage forever.
- Learner can use idempotency keys to make replay safer.
- Learner can test network failure and recovery paths with fake clients.
- Learner can explain what must change before deploying to real devices.

## 🔗 Core References

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
