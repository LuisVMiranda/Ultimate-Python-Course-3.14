from dataclasses import dataclass


@dataclass(frozen=True)
class DependencyPurpose:
    name: str
    purpose: str
    category: str
    fallback_plan: str


def review_dependency_purposes(items: list[DependencyPurpose]) -> list[str]:
    findings: list[str] = []
    allowed_categories = {"runtime", "optional", "development"}

    for item in items:
        if item.category not in allowed_categories:
            findings.append(f"{item.name}: unknown category")
        if len(item.purpose.strip()) < 12:
            findings.append(f"{item.name}: purpose is too vague")
        if not item.fallback_plan.strip():
            findings.append(f"{item.name}: missing fallback plan")

    return findings


def main() -> None:
    dependencies = [
        DependencyPurpose("httpx", "call the fictional status API", "optional", "skip API sync"),
        DependencyPurpose("rich", "pretty terminal tables", "development", "plain text output"),
        DependencyPurpose("mystery", "useful", "runtime", ""),
    ]

    for finding in review_dependency_purposes(dependencies):
        print(finding)


if __name__ == "__main__":
    main()
