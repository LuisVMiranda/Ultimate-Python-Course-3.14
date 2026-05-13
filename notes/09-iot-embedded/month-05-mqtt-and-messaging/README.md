# Month 05: MQTT and Messaging

## 🎯 Month Goal

This month teaches learners how MQTT-style publish/subscribe messaging lets device programs send sensor readings through a broker without tightly coupling every device to every consumer. By the end, learners can explain topics, brokers, payloads, QoS, retained messages, credentials, retry boundaries, privacy rules, and fake-client tests, then build a safe simulated sensor publisher capstone.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Publish/subscribe mental models | Explain clients, brokers, topics, publishers, and subscribers. |
| 2 | Payloads and topic design | Build JSON payloads and topic names that avoid private identifiers. |
| 3 | Delivery and connection tradeoffs | Choose QoS, retained messages, queue limits, and retry pacing deliberately. |
| 4 | Tested publisher capstone | Build a simulated MQTT sensor publisher with reports and deterministic tests. |

## 📚 Lessons

1. `01-publish-subscribe-topics-and-brokers.md`
2. `02-mqtt-payloads-json-and-topic-design.md`
3. `03-qos-retain-and-delivery-tradeoffs.md`
4. `04-credentials-broker-config-and-privacy-boundaries.md`
5. `05-testing-mqtt-publishers-with-fake-clients.md`
6. `06-sensor-publisher-capstone.md`

## 🧪 Capstone

Build a **sensor publisher** that can:

- Read simulated sensor readings.
- Validate readings before publishing.
- Build privacy-aware MQTT topic names.
- Encode compact JSON payloads.
- Queue bounded publish requests.
- Simulate broker availability and publish acknowledgements.
- Write a local report without broker passwords, usernames, hostnames, or real device IDs.
- Run deterministic `unittest` checks without network access.

## 🧼 Quality Gates

- Learner can explain MQTT as a broker-mediated message flow, not direct device-to-device magic.
- Learner can design topics that are useful but do not expose sensitive identifiers.
- Learner can explain why QoS improves delivery behavior but does not replace application-level validation.
- Learner can keep credentials out of code, logs, reports, and public repositories.
- Learner can test publisher logic with a fake client before using Paho or a real broker.
- Learner can explain what must change before publishing to a real network broker.

## 🔗 Core References

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [OASIS MQTT Version 5.0 specification](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
- [Eclipse Paho MQTT Python Client documentation](https://eclipse.dev/paho/files/paho.mqtt.python/html/index.html)
