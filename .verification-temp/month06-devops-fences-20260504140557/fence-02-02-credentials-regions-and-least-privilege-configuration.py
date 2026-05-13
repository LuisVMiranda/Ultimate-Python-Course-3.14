from dataclasses import dataclass, asdict
import json
import unittest


SECRET_HINTS = ("secret", "token", "key", "password", "credential")


@dataclass(frozen=True)
class CloudConfig:
    profile: str
    region: str
    account_id: str
    permission_mode: str


def mask_identifier(value: str, visible: int = 4) -> str:
    if len(value) <= visible:
        return "***"
    return f"***{value[-visible:]}"


def validate_config(config: CloudConfig) -> list[str]:
    issues: list[str] = []
    if not config.profile or any(hint in config.profile.lower() for hint in SECRET_HINTS):
        issues.append("profile should be a non-secret alias")
    if not config.region or " " in config.region:
        issues.append("region should be explicit and compact")
    if not config.account_id.isdigit():
        issues.append("account id should be numeric before masking")
    if config.permission_mode != "read-only":
        issues.append("inventory scripts should start with read-only permissions")
    return issues


def safe_config_summary(config: CloudConfig) -> str:
    payload = asdict(config)
    payload["account_id"] = mask_identifier(config.account_id)
    return json.dumps(payload, indent=2, sort_keys=True)


class CloudConfigTests(unittest.TestCase):
    def test_safe_summary_masks_account(self) -> None:
        config = CloudConfig("dev-inventory", "us-east-1", "123456789012", "read-only")
        self.assertEqual(validate_config(config), [])
        summary = safe_config_summary(config)
        self.assertIn("***9012", summary)
        self.assertNotIn("123456789012", summary)

    def test_risky_config_is_flagged(self) -> None:
        config = CloudConfig("prod-secret-token", "us east 1", "abc", "admin")
        issues = validate_config(config)
        self.assertEqual(len(issues), 4)


if __name__ == "__main__":
    unittest.main()
