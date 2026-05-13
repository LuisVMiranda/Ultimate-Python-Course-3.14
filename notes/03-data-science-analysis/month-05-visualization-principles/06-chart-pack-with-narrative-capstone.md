# Chart Pack With Narrative Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small chart pack from validated pandas data.
- Save multiple chart files to a controlled output folder.
- Produce narrative notes with caveats and metric definitions.
- Test the chart-pack pipeline with `unittest`.
- Keep public visuals free of private identifiers.

## 🧠 Layman Explanation

A chart pack is a small set of visuals that work together. One chart may show the big comparison, another shows the trend, and another shows the spread or service risk.

The narrative is the short explanation that connects the charts. It tells the reader what to notice, what not to overclaim, and what should be checked next.

> Key mental model: a professional chart pack is charts plus context, not screenshots alone.

## 🌍 Why This Matters

Portfolio analysis projects need more than a notebook full of plots. Employers want to see that you can select useful charts, validate input data, save outputs, explain caveats, and test the pipeline.

This capstone uses synthetic sales and support data. It avoids customer names, emails, and free-text tickets so learners can publish the project safely.

## 📚 Concept Walkthrough

| Capstone Part | Purpose | Professional Habit |
|---|---|---|
| Input validation | Reject broken data early | Required columns and numeric checks |
| Chart data preparation | Make visuals auditable | Summary tables before plotting |
| Chart saving | Create reusable artifacts | Controlled output folder |
| Metadata | Preserve context | Metrics, filters, caveats |
| Tests | Protect the pipeline | Verify files and warning behavior |

## 💻 Code Example

```python
from pathlib import Path
import shutil
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


SALES = pd.DataFrame(
    [
        {"month": "2026-01", "region": "North", "channel": "Search", "revenue": 1200.00, "orders": 18},
        {"month": "2026-01", "region": "South", "channel": "Email", "revenue": 950.00, "orders": 14},
        {"month": "2026-02", "region": "North", "channel": "Search", "revenue": 1325.00, "orders": 20},
        {"month": "2026-02", "region": "West", "channel": "Partner", "revenue": 640.00, "orders": 9},
        {"month": "2026-03", "region": "South", "channel": "Email", "revenue": 1175.00, "orders": 16},
        {"month": "2026-03", "region": "West", "channel": "Partner", "revenue": 700.00, "orders": 11},
    ]
)

SUPPORT = pd.DataFrame(
    [
        {"plan": "Starter", "response_minutes": 45},
        {"plan": "Starter", "response_minutes": 30},
        {"plan": "Starter", "response_minutes": 90},
        {"plan": "Pro", "response_minutes": 12},
        {"plan": "Pro", "response_minutes": 18},
        {"plan": "Pro", "response_minutes": 22},
        {"plan": "Enterprise", "response_minutes": 8},
        {"plan": "Enterprise", "response_minutes": 7},
    ]
)


def require_columns(frame: pd.DataFrame, required: set[str], name: str) -> None:
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"{name} missing columns: {sorted(missing)}")


def prepare_sales(sales: pd.DataFrame) -> pd.DataFrame:
    require_columns(sales, {"month", "region", "channel", "revenue", "orders"}, "sales")
    data = sales.copy()
    data["period"] = pd.to_datetime(data["month"], format="%Y-%m", errors="raise")
    data["revenue"] = pd.to_numeric(data["revenue"], errors="raise")
    data["orders"] = pd.to_numeric(data["orders"], errors="raise")
    if (data[["revenue", "orders"]] < 0).any().any():
        raise ValueError("Sales metrics cannot be negative.")
    return data


def prepare_support(support: pd.DataFrame, minimum_group_size: int = 3) -> pd.DataFrame:
    require_columns(support, {"plan", "response_minutes"}, "support")
    data = support.copy()
    data["response_minutes"] = pd.to_numeric(data["response_minutes"], errors="raise")
    if (data["response_minutes"] < 0).any():
        raise ValueError("Response minutes cannot be negative.")
    counts = data["plan"].value_counts()
    safe_plans = counts.loc[counts >= minimum_group_size].index
    return data.loc[data["plan"].isin(safe_plans)].copy()


def save_revenue_by_region(sales: pd.DataFrame, output_path: Path) -> dict[str, object]:
    summary = (
        sales.groupby("region", as_index=False)
        .agg(revenue=("revenue", "sum"), orders=("orders", "sum"))
        .sort_values("revenue", ascending=False)
    )
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(summary["region"], summary["revenue"], color="#4C78A8")
    ax.set_title("Revenue by Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Revenue (USD)")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)
    return {"file": str(output_path), "metric": "Total revenue by region", "rows": int(len(summary))}


def save_monthly_revenue(sales: pd.DataFrame, output_path: Path) -> dict[str, object]:
    trend = sales.groupby("period", as_index=False).agg(revenue=("revenue", "sum")).sort_values("period")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(trend["period"], trend["revenue"], marker="o", color="#2F855A")
    ax.set_title("Monthly Revenue Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (USD)")
    ax.grid(alpha=0.25)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)
    return {"file": str(output_path), "metric": "Monthly total revenue", "rows": int(len(trend))}


def save_support_distribution(support: pd.DataFrame, output_path: Path) -> dict[str, object]:
    if support.empty:
        raise ValueError("No support groups meet the reporting threshold.")
    fig, ax = plt.subplots(figsize=(7, 4))
    support.boxplot(column="response_minutes", by="plan", ax=ax)
    ax.set_title("Support Response Time Spread")
    ax.set_xlabel("Plan")
    ax.set_ylabel("Response minutes")
    fig.suptitle("")
    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)
    return {
        "file": str(output_path),
        "metric": "Response minutes by plan",
        "caveat": "Plans with fewer than 3 tickets are suppressed.",
    }


def build_chart_pack(sales: pd.DataFrame, support: pd.DataFrame, output_dir: Path) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    clean_sales = prepare_sales(sales)
    clean_support = prepare_support(support)

    charts = [
        save_revenue_by_region(clean_sales, output_dir / "revenue_by_region.png"),
        save_monthly_revenue(clean_sales, output_dir / "monthly_revenue.png"),
        save_support_distribution(clean_support, output_dir / "support_response_spread.png"),
    ]

    total_revenue = float(clean_sales["revenue"].sum())
    top_region = (
        clean_sales.groupby("region")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .index[0]
    )

    narrative = [
        f"Total reviewed revenue is ${total_revenue:,.2f}.",
        f"{top_region} is the highest-revenue region in this sample.",
        "Support response spread excludes plans with fewer than 3 tickets.",
        "No customer names, emails, or ticket text are included in public outputs.",
    ]
    return {
        "charts": charts,
        "narrative": narrative,
        "privacy_note": "Synthetic public chart pack; private identifiers excluded.",
    }


class ChartPackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.output_dir = Path(".verification-temp/chart-pack")
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)

    def tearDown(self) -> None:
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)

    def test_chart_pack_saves_three_files(self) -> None:
        pack = build_chart_pack(SALES, SUPPORT, self.output_dir)
        self.assertEqual(len(pack["charts"]), 3)
        for chart in pack["charts"]:
            self.assertTrue(Path(chart["file"]).exists())

    def test_chart_pack_rejects_missing_columns(self) -> None:
        broken_sales = SALES.drop(columns=["revenue"])
        with self.assertRaises(ValueError):
            build_chart_pack(broken_sales, SUPPORT, self.output_dir)

    def test_public_narrative_excludes_private_identifiers(self) -> None:
        pack = build_chart_pack(SALES, SUPPORT, self.output_dir)
        text = " ".join(pack["narrative"])
        self.assertNotIn("@", text)
        self.assertIn("private identifiers excluded", pack["privacy_note"])


if __name__ == "__main__":
    unittest.main()
```

This capstone keeps plotting functions small, returns metadata, and tests the output files. The tests do not judge whether a chart is beautiful. They protect the data contract and pipeline behavior.

## 🧾 Narrative Review Questions

| Review Question | Why It Matters |
|---|---|
| Does each chart answer a different question? | Prevents duplicate visuals |
| Are metric definitions present? | Makes the pack understandable |
| Are chart files saved predictably? | Supports portfolio handoff |
| Are caveats included? | Prevents overclaiming |
| Are private identifiers excluded? | Keeps the project publishable |

## ⚠️ Common Mistakes

- Saving screenshots manually instead of reproducible chart files.
- Mixing private raw data into public chart labels.
- Writing a narrative that claims causation from descriptive charts.
- Building charts directly from dirty input without validation.
- Forgetting to test the chart-pack pipeline.

## 💡 Reminder

A chart pack should be rerunnable, explainable, and safe to share.

## 🧼 Clean-Code Lens

- Keep validation, preparation, plotting, and narrative generation separate.
- Return metadata from every chart function.
- Save output under a controlled folder.
- Use tests for missing columns and expected files.
- Remove generated files in test cleanup.

## 🧪 Practice Tasks

1. Add a fourth chart for revenue by channel.
2. Add a warning when a chart uses fewer than three months of data.
3. Write a Markdown-style narrative section from the returned metadata.
4. Add a test that confirms the output filenames are stable.
5. Add a `minimum_group_size` parameter to `build_chart_pack()`.

## ✅ Knowledge Check

1. What makes a chart pack different from a single chart?
2. Why should chart functions return metadata?
3. What should tests verify in a chart-pack pipeline?
4. Why should private identifiers be excluded from public visuals?
5. Why is it risky to claim causation from this capstone's charts?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: multiple questions, metadata, tests, privacy, causation limits
  WATCH: screenshots, private labels, unvalidated input
END

PRACTICE
BEGIN
  ADD: chart function + metadata + test
  UPDATE: narrative caveat and stable filename
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `shutil` documentation](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas User Guide: Chart visualization](https://pandas.pydata.org/docs/user_guide/visualization.html)
- [pandas API reference: `DataFrame.plot`](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.plot.html)
- [Matplotlib quick start guide](https://matplotlib.org/stable/users/explain/quick_start.html)

## 🧭 Takeaways

- A chart pack combines visuals, narrative, metadata, caveats, and tests.
- Public visuals must exclude private identifiers and fragile tiny groups.
- Portfolio-ready analysis is reproducible, not manually assembled screenshots.
