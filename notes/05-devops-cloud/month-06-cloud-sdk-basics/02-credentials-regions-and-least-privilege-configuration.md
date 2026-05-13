# 02 - Credentials, Regions, And Least-Privilege Configuration

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain credentials and least privilege in practical terms.
- Separate cloud configuration from inventory logic.
- Redact secret-looking values before reporting.
- Validate region and profile names safely.

## 🧠 Layman Explanation

Cloud credentials are like a badge for a restricted building. The badge should only open the rooms needed for a specific job. A script that inventories resources does not need permission to delete servers, change networks, or read customer data.

Least privilege means giving the script the smallest useful permission set. For a beginner inventory tool, that usually means read-only permissions for a limited account, service, and region.

> Mental model: a cloud script should carry a visitor badge, not a master key.

## 🌍 Why This Matters

Many cloud incidents start with ordinary automation that had too much access or logged too much detail. A useful inventory report can still leak secrets if it prints environment variables, full tokens, raw credential file paths, or private account names.

| Configuration Piece | Safe Habit | Unsafe Habit |
|---|---|---|
| Profile name | Use a non-secret alias | Treat it like proof of identity |
| Region | Validate expected format | Fall back silently to production |
| Access token | Never print it | Include it in debug output |
| Account ID | Mask in summaries | Paste full IDs in screenshots |
| Permissions | Read-only by default | Broad administrator role |

## 📚 Concept Walkthrough

SDKs commonly discover credentials from environment variables, config files, managed identities, or local login tools. This lesson does not teach provider-specific setup commands because those change and depend on your organization. Instead, it teaches the safer shape your Python code should have:

- accept a profile or credential source name;
- accept a region explicitly;
- never accept raw secret values as normal report fields;
- redact before logging;
- fail fast when required scope is missing.

## 💻 Code Example

This code builds a safe report from cloud configuration. It redacts sensitive values and validates simple scope rules.

```python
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
```

## ⚠️ Common Mistakes

- Passing raw API keys through ordinary command-line arguments.
- Logging the entire environment while debugging a cloud script.
- Letting a missing region silently default to the wrong account or region.
- Testing with administrator permissions because it is faster.

## 💡 Reminder

Your script should be able to explain its scope without revealing the secrets that make the scope possible.

## 🧼 Clean-Code Lens

- Keep configuration in a dedicated object.
- Mask identifiers before writing summaries.
- Validate permission mode before collecting data.
- Keep redaction helpers small and easy to test.
- Treat debug output as a potential data leak.

## 🧪 Practice Tasks

1. Add a validation rule for allowed regions.
2. Change `mask_identifier` so it keeps only the final two characters.
3. Add a `project_tag` field and decide whether it should be masked.
4. Write a short warning message for a script that finds `permission_mode="admin"`.

## ✅ Knowledge Check

1. What does least privilege mean for a cloud inventory script?
2. Why should raw tokens stay out of command-line arguments and logs?
3. Why is an explicit region safer than an invisible default?
4. What does the example mask before writing JSON?
5. Why should redaction be tested?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: read-only, narrow account, narrow region
  WATCH: shell history, logs, screenshots, artifacts
  CONSIDER: explicit region prevents wrong-scope inventory
  WATCH: account id masking and test coverage
END
```

## 🔗 Resources

- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Boto3 credentials guide](https://docs.aws.amazon.com/boto3/latest/guide/credentials.html)
- [Azure authentication overview for Python](https://learn.microsoft.com/en-us/azure/developer/python/sdk/authentication/overview)
- [Google Cloud authentication documentation](https://cloud.google.com/docs/authentication)

## 🧭 Takeaways

- Credentials prove access; they should not become report data.
- Least-privilege inventory starts read-only and narrow.
- Redaction is ordinary application logic and deserves tests.
