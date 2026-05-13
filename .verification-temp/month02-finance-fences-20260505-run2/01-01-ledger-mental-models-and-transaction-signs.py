from decimal import Decimal

MONEY_PLACES = Decimal("0.01")


def money(value: str) -> Decimal:
    return Decimal(value).quantize(MONEY_PLACES)


transactions = [
    {"date": "2026-05-01", "type": "income", "description": "Fictional paycheck", "amount": money("1200.00")},
    {"date": "2026-05-02", "type": "expense", "description": "Groceries", "amount": money("-83.45")},
    {"date": "2026-05-03", "type": "expense", "description": "Transit pass", "amount": money("-35.00")},
]

balance = sum((item["amount"] for item in transactions), Decimal("0.00"))

print(f"Ledger balance: {balance.quantize(MONEY_PLACES)}")
