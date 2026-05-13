from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AppScope:
    user: str
    job: str
    data_kept: tuple[str, ...]
    must_not_do: tuple[str, ...]


def describe_scope(scope: AppScope) -> str:
    data = ", ".join(scope.data_kept)
    limits = "; ".join(scope.must_not_do)
    return (
        f"User: {scope.user}\n"
        f"Job: {scope.job}\n"
        f"Local data: {data}\n"
        f"Boundaries: {limits}"
    )


def layer_plan() -> list[str]:
    return [
        "domain.py: validated ServiceCase records",
        "repository.py: SQLite persistence with parameterized SQL",
        "presenters.py: display rows and user-facing summaries",
        "app.py: Tkinter shell, explicit --show launch",
        "tests.py: headless model and repository checks",
    ]


def main() -> None:
    scope = AppScope(
        user="Fictional repair-desk coordinator",
        job="Track open service cases on one local computer",
        data_kept=("case title", "priority", "status", "short note"),
        must_not_do=(
            "store real customer secrets",
            "upload data",
            "run shell commands",
            "hide database paths from reviewers",
        ),
    )
    print(describe_scope(scope))
    print("\nPlanned layers:")
    for item in layer_plan():
        print(f"- {item}")


if __name__ == "__main__":
    main()
