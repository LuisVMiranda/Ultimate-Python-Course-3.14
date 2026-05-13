from dataclasses import dataclass


@dataclass(frozen=True)
class StorageDecision:
    choice: str
    reason: str


def choose_storage(records: int, needs_search: bool, user_edits_often: bool) -> StorageDecision:
    if records <= 0:
        raise ValueError("records must be positive")
    if records < 20 and not needs_search:
        return StorageDecision("JSON", "Small structured settings or drafts are easy to read.")
    if needs_search or user_edits_often:
        return StorageDecision("SQLite", "Queries and updates should stay structured and reliable.")
    return StorageDecision("CSV", "Flat rows are useful when spreadsheet export matters most.")


def main() -> None:
    decision = choose_storage(records=500, needs_search=True, user_edits_often=True)
    print(f"Use {decision.choice}: {decision.reason}")


if __name__ == "__main__":
    main()
