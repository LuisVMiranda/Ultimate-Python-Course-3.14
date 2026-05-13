from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Asset:
    asset_id: str
    name: str
    classification: str
    owner: str


@dataclass(frozen=True)
class AbuseCase:
    case_id: str
    actor: str
    target_asset_id: str
    scenario: str
    control_idea: str


ALLOWED_CLASSIFICATIONS = {"public", "internal", "confidential", "restricted"}


def validate_assets_and_abuse_cases(assets: list[Asset], cases: list[AbuseCase]) -> list[str]:
    asset_ids = {asset.asset_id for asset in assets}
    if len(asset_ids) != len(assets):
        raise ValueError("asset IDs must be unique")

    findings: list[str] = []
    for asset in assets:
        if asset.classification not in ALLOWED_CLASSIFICATIONS:
            findings.append(f"{asset.asset_id}: unsupported classification")
        if not asset.owner.strip():
            findings.append(f"{asset.asset_id}: missing owner")

    for case in cases:
        if case.target_asset_id not in asset_ids:
            findings.append(f"{case.case_id}: target asset is not listed")
        if not case.control_idea.strip():
            findings.append(f"{case.case_id}: missing control idea")
        if len(case.scenario) > 180:
            findings.append(f"{case.case_id}: scenario should be concise and review-friendly")
    return findings


if __name__ == "__main__":
    assets = [Asset("A1", "user session cookie", "restricted", "web team")]
    cases = [
        AbuseCase(
            "AB1",
            "anonymous visitor",
            "A1",
            "Visitor attempts to reuse or tamper with another user's session.",
            "Use signed cookies, expiration, and server-side authorization checks.",
        )
    ]
    print(validate_assets_and_abuse_cases(assets, cases) or ["inventory ready for review"])
