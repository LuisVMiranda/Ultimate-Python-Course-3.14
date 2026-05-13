from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OperatorContract:
    input_dir: Path
    output_dir: Path
    environment: str
    timeout_seconds: int
    write_bundle: bool


def validate_contract(contract: OperatorContract) -> list[str]:
    errors: list[str] = []
    input_root = contract.input_dir.resolve()
    output_root = contract.output_dir.resolve()

    if not contract.input_dir.exists():
        errors.append("input directory does not exist")
    if contract.environment not in {"dev", "staging", "prod-preview"}:
        errors.append("environment must be dev, staging, or prod-preview")
    if contract.timeout_seconds < 1 or contract.timeout_seconds > 120:
        errors.append("timeout must be between 1 and 120 seconds")
    if output_root == input_root or input_root in output_root.parents:
        errors.append("output directory must not be inside input directory")
    if output_root.anchor != input_root.anchor:
        errors.append("input and output should stay on the same filesystem anchor")

    return errors


def describe_contract(contract: OperatorContract) -> str:
    bundle_mode = "with evidence bundle" if contract.write_bundle else "reports only"
    return (
        f"Run {contract.environment} operations review from "
        f"{contract.input_dir} into {contract.output_dir} ({bundle_mode})."
    )


if __name__ == "__main__":
    contract = OperatorContract(
        input_dir=Path("fixtures/cloud-ops"),
        output_dir=Path(".generated/cloud-ops-report"),
        environment="staging",
        timeout_seconds=30,
        write_bundle=True,
    )
    print(describe_contract(contract))
    print(validate_contract(contract))