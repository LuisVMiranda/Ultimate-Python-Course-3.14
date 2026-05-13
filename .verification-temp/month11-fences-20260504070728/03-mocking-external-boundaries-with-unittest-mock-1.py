from __future__ import annotations

import unittest
from dataclasses import dataclass
from unittest.mock import Mock, create_autospec


@dataclass(frozen=True)
class DeliveryResult:
    status: str
    detail: str


class NotificationClient:
    def send(self, recipient: str, subject: str, body: str) -> DeliveryResult:
        raise NotImplementedError


def deliver_review_alert(client: NotificationClient, recipient: str, issue_count: int) -> DeliveryResult:
    if "@" not in recipient:
        return DeliveryResult("blocked", "invalid recipient")
    if issue_count < 1:
        return DeliveryResult("skipped", "nothing to send")

    subject = "Automation review needed"
    body = f"{issue_count} automation issue(s) need review."
    return client.send(recipient, subject, body)


class MockBoundaryTests(unittest.TestCase):
    def test_client_receives_clean_payload(self) -> None:
        client = create_autospec(NotificationClient, instance=True)
        client.send.return_value = DeliveryResult("sent", "accepted")

        result = deliver_review_alert(client, "ops@example.com", 2)

        self.assertEqual(result.status, "sent")
        client.send.assert_called_once_with(
            "ops@example.com",
            "Automation review needed",
            "2 automation issue(s) need review.",
        )

    def test_invalid_recipient_does_not_call_client(self) -> None:
        client = create_autospec(NotificationClient, instance=True)

        result = deliver_review_alert(client, "bad-recipient", 2)

        self.assertEqual(result.status, "blocked")
        client.send.assert_not_called()

    def test_transport_failure_can_be_simulated(self) -> None:
        client = create_autospec(NotificationClient, instance=True)
        client.send.side_effect = TimeoutError("gateway timeout")

        with self.assertRaises(TimeoutError):
            deliver_review_alert(client, "ops@example.com", 2)

    def test_simple_mock_can_record_low_risk_callback(self) -> None:
        callback = Mock()
        callback("prepared", files=3)

        callback.assert_called_once_with("prepared", files=3)


if __name__ == "__main__":
    unittest.main()
