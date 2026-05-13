# Fixtures, Mocks, and Deterministic Time

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build local test fixtures for finance examples.
- Use deterministic dates instead of calling "today" inside calculations.
- Mock provider-like inputs without calling live services.
- Keep file, time, and network boundaries outside core calculations.

## 🧠 Layman Explanation

A test fixture is a prepared practice scenario. It is like setting up a sample receipt, a sample statement, and a sample calendar date before checking a finance workflow.

If the test depends on the real current date or a live provider, the answer can change tomorrow. Deterministic tests keep the same inputs every time.

> Key mental model: a deterministic finance test controls the calendar, files, and outside data before checking the rule.

## 🌍 Why This Matters

Finance tools often depend on dates, CSV files, provider payloads, or generated reports. If tests use real accounts, real API calls, or the system clock directly, they become risky and flaky.

| Boundary | Risk | Safer Test Pattern |
|---|---|---|
| Current date | Test passes today and fails next month | Pass `as_of` into the function |
| Filesystem | Writes to the wrong folder | Use test-created local fixture paths |
| Provider payload | Live data changes | Use mocked or saved fictional payloads |
| API key | Secret exposure | Never require secrets in unit tests |
| Report output | Privacy leak | Write minimized fictional reports |

This lesson avoids live network calls. Provider-like data is mocked locally so learners can practice test structure without risking secrets, rate limits, or real financial data.

## 📚 Concept Walkthrough

| Term | Meaning | Finance Use |
|---|---|---|
| Fixture | Known test input | Fictional CSV rows |
| Mock | Controlled replacement | Fake quote provider |
| Deterministic time | Explicit date input | `date(2026, 5, 5)` |
| Side effect | File, network, or clock interaction | Isolate at the edge |
| Dependency injection | Passing a dependency in | Pass provider function into report builder |

The key design move is simple: do not let core financial calculations reach out to the world. Give them the data they need.

## 💻 Code Example

This example tests a report builder that receives a quote provider function. The test uses a mock instead of a network call.

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from unittest.mock import Mock


@dataclass(frozen=True)
class Holding:
    symbol: str
    quantity: Decimal


@dataclass(frozen=True)
class HoldingValue:
    symbol: str
    market_value: Decimal
    as_of: date


def build_holding_values(
    holdings: list[Holding],
    as_of: date,
    quote_provider,
) -> list[HoldingValue]:
    values: list[HoldingValue] = []
    for holding in holdings:
        price = quote_provider(holding.symbol, as_of)
        values.append(
            HoldingValue(
                symbol=holding.symbol,
                market_value=(holding.quantity * price).quantize(Decimal("0.01")),
                as_of=as_of,
            )
        )
    return values


class DeterministicProviderTests(unittest.TestCase):
    def test_holding_values_use_injected_date_and_provider(self) -> None:
        provider = Mock(return_value=Decimal("12.50"))
        holdings = [Holding("FICT", Decimal("3"))]
        as_of = date(2026, 5, 5)

        values = build_holding_values(holdings, as_of, provider)

        self.assertEqual(values[0].market_value, Decimal("37.50"))
        self.assertEqual(values[0].as_of, as_of)
        provider.assert_called_once_with("FICT", as_of)

    def test_multiple_holdings_call_provider_for_each_symbol(self) -> None:
        prices = {"AAA": Decimal("2.00"), "BBB": Decimal("4.00")}

        def provider(symbol: str, as_of: date) -> Decimal:
            return prices[symbol]

        holdings = [Holding("AAA", Decimal("5")), Holding("BBB", Decimal("3"))]

        values = build_holding_values(holdings, date(2026, 5, 5), provider)

        self.assertEqual([value.market_value for value in values], [Decimal("10.00"), Decimal("12.00")])


if __name__ == "__main__":
    unittest.main()
```

The production version might call a real provider at the edge of the application. The unit test should not need that provider.

## ⚠️ Common Mistakes

- Calling `date.today()` inside a calculation and then struggling to test month-end behavior.
- Requiring API keys for unit tests.
- Using real customer CSV exports as fixtures.
- Mocking so much that the test no longer checks a meaningful rule.
- Testing generated files without cleaning up a controlled fixture folder.

## 💡 Reminder

If a test result can change because the clock, network, or provider changed, control that dependency before asserting financial behavior.

## 🧼 Clean-Code Lens

- Pass dates, providers, and paths into functions instead of hiding them as globals.
- Keep provider mocks simple and realistic.
- Use fictional symbols, account labels, and values in fixtures.
- Test both the returned calculation and important dependency calls.
- Avoid broad mocks around the function being tested.

## 🧪 Practice Tasks

1. Add a provider that raises `KeyError` for an unknown symbol and test how your code handles it.
2. Create a temporary fixture CSV in a test and parse it with a separate function.
3. Add an `as_of` field to a report dictionary and assert that it matches the injected date.
4. Write one test that proves no live provider function is needed for the core calculation.

## ✅ Knowledge Check

1. Why should tests avoid depending on the real current date?
2. What is the purpose of injecting a provider function?
3. Why are live API calls a poor fit for unit tests?
4. What makes a fixture privacy-safe?
5. When is checking `assert_called_once_with()` useful?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: repeatability, month boundary, deterministic expected result
END

QUESTION 2
BEGIN
  CONSIDER: isolation, test control, no network, replaceable dependency
END

QUESTION 3
BEGIN
  CONSIDER: flakiness, secrets, rate limits, changing data
END

QUESTION 4
BEGIN
  CONSIDER: fictional values, no real identifiers, minimized shape
END

QUESTION 5
BEGIN
  CONSIDER: dependency contract, correct arguments, provider boundary
END
```

## 🔗 Resources

- [Python 3.14 `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Deterministic finance tests control time, files, and outside data.
- Mock provider-like inputs at the boundary, not the calculation itself.
- Core calculations should be testable without secrets, networks, or real financial records.
