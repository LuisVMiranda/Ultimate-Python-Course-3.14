from decimal import Decimal, InvalidOperation
from pathlib import Path
from openpyxl import Workbook, load_workbook


EXPECTED_HEADERS = ["Item", "Quantity", "Unit Cost"]


def create_sample_inventory(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Inventory"
    sheet.append(EXPECTED_HEADERS)
    sheet.append(["Keyboard", 10, "29.90"])
    sheet.append(["Mouse", 15, "14.50"])
    workbook.save(path)


def parse_money(value: object, row_number: int) -> Decimal:
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Row {row_number}: unit cost is not a valid decimal") from exc
    if amount < Decimal("0"):
        raise ValueError(f"Row {row_number}: unit cost cannot be negative")
    return amount


def read_inventory(path: Path) -> list[dict[str, object]]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook["Inventory"]
    rows = list(sheet.iter_rows(values_only=True))
    headers = list(rows[0])
    if headers != EXPECTED_HEADERS:
        raise ValueError(f"Expected headers {EXPECTED_HEADERS}, got {headers}")

    records: list[dict[str, object]] = []
    for row_number, row in enumerate(rows[1:], start=2):
        item, quantity, unit_cost = row
        if not item:
            raise ValueError(f"Row {row_number}: item is required")
        if not isinstance(quantity, int) or quantity < 0:
            raise ValueError(f"Row {row_number}: quantity must be a non-negative integer")
        records.append({
            "item": str(item),
            "quantity": quantity,
            "unit_cost": parse_money(unit_cost, row_number),
        })
    return records


if __name__ == "__main__":
    workbook_path = Path("generated-office-output") / "inventory.xlsx"
    create_sample_inventory(workbook_path)
    for record in read_inventory(workbook_path):
        print(record)