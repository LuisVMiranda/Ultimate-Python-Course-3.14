from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VersionPolicyFinding:
    raw: str
    label: str
    evidence: str
    next_step: str


def classify_version_policy(requirement: str) -> VersionPolicyFinding:
    raw = requirement.strip()

    if not raw:
        return VersionPolicyFinding(raw, "empty_line", "line has no dependency", "Ignore blank lines.")

    if raw.startswith("-e ") or raw.startswith("--editable"):
        return VersionPolicyFinding(raw, "editable_install_review", "editable install can execute local project code", "Confirm this is development-only.")

    if " @ " in raw or "://" in raw:
        return VersionPolicyFinding(raw, "direct_reference_review", "dependency points to a direct source", "Confirm source approval and integrity evidence.")

    if "==" in raw and "--hash=" in raw:
        return VersionPolicyFinding(raw, "exact_pin_with_hash", "exact version includes hash evidence", "Confirm the hash came from an approved lock workflow.")

    if "==" in raw:
        return VersionPolicyFinding(raw, "exact_pin_review", "exact version is declared", "Confirm update cadence and vulnerability review.")

    if "~=" in raw:
        return VersionPolicyFinding(raw, "compatible_range_review", "compatible-release range is declared", "Confirm whether lockfile resolves the final version.")

    if any(operator in raw for operator in [">=", ">", "<=", "<", "!="]):
        return VersionPolicyFinding(raw, "broad_range_review", "range can resolve differently over time", "Confirm lockfile or resolver policy.")

    return VersionPolicyFinding(raw, "unpinned_dependency_review", "no version policy is visible", "Add a pin, lockfile, or documented reason.")


samples = [
    "requests==2.32.0",
    "flask>=3",
    "httpx~=0.27",
    "internal-client @ https://packages.example.invalid/internal-client-1.0.tar.gz",
    "rich",
]

for sample in samples:
    print(classify_version_policy(sample))