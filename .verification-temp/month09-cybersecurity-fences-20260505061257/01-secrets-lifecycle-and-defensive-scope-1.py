from __future__ import annotations

from dataclasses import dataclass


SECRET_TYPES = {
    "api_key": "service API access",
    "password": "user or service login",
    "private_key": "cryptographic identity",
    "database_url": "database connection",
    "session_token": "temporary authenticated session",
}


@dataclass(frozen=True)
class SecretRecord:
    name: str
    secret_type: str
    owner: str
    storage: str
    rotation_days: int
    visible_to: tuple[str, ...]


def review_secret(record: SecretRecord) -> list[str]:
    issues: list[str] = []
    if record.secret_type not in SECRET_TYPES:
        issues.append("unsupported secret type")
    if not record.owner.strip():
        issues.append("missing owner")
    if record.storage.lower() in {"source code", "plain text file", "shared document"}:
        issues.append("unsafe storage location")
    if record.rotation_days <= 0 or record.rotation_days > 180:
        issues.append("rotation window needs review")
    if len(record.visible_to) > 3:
        issues.append("visibility may be broader than least privilege")
    return issues or ["inventory record looks reviewable"]


def main() -> None:
    record = SecretRecord(
        name="billing-api-token",
        secret_type="api_key",
        owner="payments-team",
        storage="secret manager",
        rotation_days=90,
        visible_to=("deploy-bot", "payments-oncall"),
    )
    print(review_secret(record))


if __name__ == "__main__":
    main()