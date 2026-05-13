from dataclasses import dataclass
import re


@dataclass(frozen=True)
class NameEvidence:
    distribution_name: str
    documented_install_name: str
    documented_import_names: tuple[str, ...]
    packaged_import_names: tuple[str, ...]
    cli_command_names: tuple[str, ...]


def normalize_distribution_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def is_valid_import_name(name: str) -> bool:
    parts = name.split(".")
    return all(part.isidentifier() for part in parts)


def review_name_evidence(evidence: NameEvidence) -> list[str]:
    issues: list[str] = []

    if normalize_distribution_name(evidence.distribution_name) != normalize_distribution_name(
        evidence.documented_install_name
    ):
        issues.append("Documented install name does not match distribution metadata")

    for import_name in evidence.documented_import_names:
        if not is_valid_import_name(import_name):
            issues.append(f"Documented import name is not importable Python syntax: {import_name}")

    missing_imports = set(evidence.documented_import_names) - set(evidence.packaged_import_names)
    for import_name in sorted(missing_imports):
        issues.append(f"Documented import is not listed as packaged: {import_name}")

    for command_name in evidence.cli_command_names:
        if " " in command_name or not command_name:
            issues.append(f"CLI command name is not command-friendly: {command_name!r}")

    return issues


if __name__ == "__main__":
    demo = NameEvidence(
        distribution_name="ledger-tools",
        documented_install_name="Ledger_Tools",
        documented_import_names=("ledger_tools", "ledger-tools"),
        packaged_import_names=("ledger_tools",),
        cli_command_names=("ledger-tools",),
    )

    for issue in review_name_evidence(demo):
        print(issue)
