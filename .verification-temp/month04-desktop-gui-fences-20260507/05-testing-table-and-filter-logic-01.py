import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int

    def __post_init__(self) -> None:
        if not self.sku.strip():
            raise ValueError("SKU is required.")
        if self.quantity < 0 or self.reorder_level < 0:
            raise ValueError("Quantities cannot be negative.")

    def needs_reorder(self) -> bool:
        return self.quantity <= self.reorder_level

    def row_values(self) -> tuple[str, str, str, str]:
        status = "LOW" if self.needs_reorder() else "OK"
        return (self.sku, self.name, str(self.quantity), status)


def filter_low_stock(items: list[InventoryItem]) -> list[InventoryItem]:
    return [item for item in items if item.needs_reorder()]


class InventoryLogicTests(unittest.TestCase):
    def test_equal_quantity_and_reorder_level_is_low_stock(self) -> None:
        item = InventoryItem("LAB-001", "Printer labels", "Supplies", 10, 10)
        self.assertTrue(item.needs_reorder())

    def test_negative_quantity_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            InventoryItem("LAB-002", "Broken sample", "Supplies", -1, 5)

    def test_low_stock_filter_keeps_only_matching_items(self) -> None:
        items = [
            InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
            InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
        ]
        self.assertEqual([item.sku for item in filter_low_stock(items)], ["LAB-001"])

    def test_row_values_are_display_ready_strings(self) -> None:
        item = InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5)
        self.assertEqual(item.row_values(), ("OPS-014", "USB-C cable", "15", "OK"))


def main() -> None:
    unittest.main(verbosity=2)


if __name__ == "__main__":
    main()