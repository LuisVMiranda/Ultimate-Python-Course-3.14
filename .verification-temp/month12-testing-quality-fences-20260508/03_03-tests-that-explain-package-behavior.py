from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ReceiptLine:
    name: str
    quantity: int
    unit_price: Decimal


def line_total(line: ReceiptLine) -> Decimal:
    if not line.name.strip():
        raise ValueError("line name is required")
    if line.quantity < 1:
        raise ValueError("quantity must be at least 1")
    if line.unit_price < Decimal("0.00"):
        raise ValueError("unit price cannot be negative")
    return line.unit_price * line.quantity


def receipt_total(lines: list[ReceiptLine]) -> Decimal:
    if not lines:
        raise ValueError("at least one receipt line is required")
    total = Decimal("0.00")
    for line in lines:
        total += line_total(line)
    return total


def test_receipt_total_adds_fictional_lines() -> None:
    lines = [
        ReceiptLine("Support setup", 2, Decimal("25.00")),
        ReceiptLine("Training seat", 1, Decimal("15.50")),
    ]

    assert receipt_total(lines) == Decimal("65.50")


def test_line_total_rejects_negative_quantity() -> None:
    line = ReceiptLine("Support setup", 0, Decimal("25.00"))

    try:
        line_total(line)
    except ValueError as error:
        assert str(error) == "quantity must be at least 1"
    else:
        raise AssertionError("quantity below one should be rejected")