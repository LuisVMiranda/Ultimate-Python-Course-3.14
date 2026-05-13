from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DependencyRecord:
    name: str
    category: str
    free_threaded_status: str
    used_in_threads: bool


def classify_dependency(record: DependencyRecord) -> str:
    category = record.category.lower()
    status = record.free_threaded_status.lower()

    if not record.used_in_threads:
        return "low: not used inside threaded work"
    if status == "supported":
        return "low: documented support"
    if category == "binary-extension":
        return "high: extension compatibility must be verified"
    if status == "unknown":
        return "medium: compatibility unknown"
    return "medium: review package documentation"


def review_dependencies(records: list[DependencyRecord]) -> dict[str, str]:
    return {record.name: classify_dependency(record) for record in records}


def main() -> None:
    dependencies = [
        DependencyRecord("fictional-json-tools", "pure-python", "supported", True),
        DependencyRecord("fictional-fast-math", "binary-extension", "unknown", True),
        DependencyRecord("fictional-report-theme", "pure-python", "unknown", False),
    ]
    for name, risk in review_dependencies(dependencies).items():
        print(f"{name}: {risk}")


if __name__ == "__main__":
    main()