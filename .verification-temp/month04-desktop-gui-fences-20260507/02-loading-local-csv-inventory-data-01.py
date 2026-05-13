import csv
from dataclasses import dataclass
from pathlib import Path


REQUIRED_COLUMNS = {"sku", "name", "category", "quantity", "reorder_level"}


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int


def parse_positive_int(value: str, field_name: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a whole number.") from exc
    if number < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    return number


def item_from_row(row: dict[str, str]) -> InventoryItem:
    sku = row["sku"].strip()
    name = row["name"].strip()
    category = row["category"].strip()
    if not sku or not name or not category:
        raise ValueError("SKU, name, and category are required.")
    return InventoryItem(
        sku=sku,
        name=name,
        category=category,
        quantity=parse_positive_int(row["quantity"].strip(), "quantity"),
        reorder_level=parse_positive_int(row["reorder_level"].strip(), "reorder level"),
    )


def load_inventory(path: Path) -> list[InventoryItem]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        headers = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - headers
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}.")
        return [item_from_row(row) for row in reader]


def write_sample(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "sku,name,category,quantity,reorder_level\n"
        "LAB-001,Printer labels,Supplies,8,10\n"
        "OPS-014,USB-C cable,Equipment,15,5\n",
        encoding="utf-8",
    )


def main() -> None:
    path = Path(".generated-desktop-gui-month04") / "inventory.csv"
    write_sample(path)
    for item in load_inventory(path):
        print(f"{item.sku}: {item.name} ({item.quantity})")


if __name__ == "__main__":
    main()