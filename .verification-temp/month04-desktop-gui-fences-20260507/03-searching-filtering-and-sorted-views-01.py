from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int

    def needs_reorder(self) -> bool:
        return self.quantity <= self.reorder_level


def matches_search(item: InventoryItem, search_text: str) -> bool:
    query = search_text.strip().casefold()
    if not query:
        return True
    searchable = f"{item.sku} {item.name} {item.category}".casefold()
    return query in searchable


def filter_inventory(
    items: list[InventoryItem],
    search_text: str = "",
    category: str = "All",
    low_stock_only: bool = False,
) -> list[InventoryItem]:
    filtered: list[InventoryItem] = []
    for item in items:
        if category != "All" and item.category != category:
            continue
        if low_stock_only and not item.needs_reorder():
            continue
        if not matches_search(item, search_text):
            continue
        filtered.append(item)
    return sorted(filtered, key=lambda item: (item.category, item.name, item.sku))


def main() -> None:
    items = [
        InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
        InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
        InventoryItem("OPS-002", "Desk labels", "Supplies", 25, 10),
    ]
    for item in filter_inventory(items, search_text="label", category="Supplies"):
        print(f"{item.sku}: {item.name}")
    print(f"Original count still {len(items)}")


if __name__ == "__main__":
    main()