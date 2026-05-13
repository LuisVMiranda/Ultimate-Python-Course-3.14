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

    def table_row(self) -> tuple[str, str, str, str, str]:
        status = "LOW" if self.needs_reorder() else "OK"
        return (
            self.sku,
            self.name,
            self.category,
            str(self.quantity),
            status,
        )


def summarize(items: list[InventoryItem]) -> str:
    rows = ["SKU | Name | Category | Quantity | Status"]
    for item in items:
        rows.append(" | ".join(item.table_row()))
    return "\n".join(rows)


def main() -> None:
    items = [
        InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
        InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
    ]
    print(summarize(items))


if __name__ == "__main__":
    main()