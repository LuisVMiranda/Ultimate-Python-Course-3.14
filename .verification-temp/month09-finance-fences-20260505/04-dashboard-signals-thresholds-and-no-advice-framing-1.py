from __future__ import annotations

from decimal import Decimal, InvalidOperation


def decimal_from_report(report: dict[str, object], key: str) -> Decimal:
    try:
        return Decimal(str(report[key]))
    except (KeyError, InvalidOperation) as exc:
        raise ValueError(f"Report field {key!r} must be a decimal string.") from exc


def build_dashboard_signals(report: dict[str, object]) -> list[dict[str, str]]:
    income = decimal_from_report(report, "income")
    expenses = decimal_from_report(report, "expenses")
    net_flow = decimal_from_report(report, "net_flow")
    signals: list[dict[str, str]] = []

    if income == 0 and expenses > 0:
        signals.append({
            "code": "expense_without_income",
            "severity": "review",
            "message": "Expenses exist for this period, but no income records were included.",
        })
    elif income > 0:
        expense_ratio = expenses / income
        if expense_ratio >= Decimal("0.80"):
            signals.append({
                "code": "expense_ratio_review",
                "severity": "review",
                "message": "Expenses are at or above the selected 80 percent review threshold.",
            })

    if net_flow < 0:
        signals.append({
            "code": "negative_net_flow",
            "severity": "review",
            "message": "Net flow is negative for this report period.",
        })

    if not signals:
        signals.append({
            "code": "no_review_signal",
            "severity": "info",
            "message": "No configured review thresholds were triggered.",
        })

    return signals


sample_report = {
    "income": "3000.00",
    "expenses": "2550.00",
    "net_flow": "450.00",
}

for signal in build_dashboard_signals(sample_report):
    print(f"{signal['severity']}: {signal['code']} - {signal['message']}")
