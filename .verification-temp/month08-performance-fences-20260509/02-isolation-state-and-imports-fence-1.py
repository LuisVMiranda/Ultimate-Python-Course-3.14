from __future__ import annotations

from dataclasses import dataclass


TAX_RATE = 0.08


@dataclass(frozen=True)
class InvoiceSummary:
    invoice_id: str
    subtotal_cents: int
    tax_cents: int
    total_cents: int


def summarize_invoice(invoice_id: str, item_cents: tuple[int, ...], tax_rate: float) -> InvoiceSummary:
    if not invoice_id.strip():
        raise ValueError("invoice_id is required")
    if any(amount < 0 for amount in item_cents):
        raise ValueError("item amounts must not be negative")

    subtotal = sum(item_cents)
    tax = round(subtotal * tax_rate)
    return InvoiceSummary(
        invoice_id=invoice_id,
        subtotal_cents=subtotal,
        tax_cents=tax,
        total_cents=subtotal + tax,
    )


def main() -> None:
    summary = summarize_invoice("INV-100", (1299, 2500, 799), TAX_RATE)
    print(summary)


if __name__ == "__main__":
    main()