from decimal import Decimal


def normalize_total(value: str) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"))
