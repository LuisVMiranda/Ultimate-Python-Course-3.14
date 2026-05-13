# Visual Questions And Chart Selection

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why every chart should begin with a question.
- Match common data questions to common chart types.
- Detect chart choices that make analysis harder or misleading.
- Build a small chart-plan table before writing plotting code.
- Include chart caveats before sharing a visual.

## 🧠 Layman Explanation

A chart is not decoration. It is a visual answer to a question.

If the question is "Which region sold the most?", a bar chart usually works. If the question is "Did revenue rise over time?", a line chart usually works. If the question is "Are ticket response times usually short or spread out?", a distribution chart works better than a single average.

> Key mental model: choose the chart after you know the question, the comparison, and the audience.

## 🌍 Why This Matters

Real analysts often lose trust by showing attractive charts that do not answer the decision-maker's question. A hiring manager wants to see that you can explain why a chart exists, what data it uses, what it hides, and what decision it supports.

This lesson teaches the planning step before plotting. Planning protects you from common mistakes: using pie charts for too many categories, using line charts for unordered labels, hiding missing data, or publishing private segments that should be grouped.

## 📚 Concept Walkthrough

| Question Type | Good Chart Starting Point | Watch For |
|---|---|---|
| Compare categories | Bar chart | Too many categories or missing units |
| Show change over time | Line chart | Gaps, uneven intervals, cherry-picked dates |
| Show distribution | Histogram or box plot | Outliers, bin choices, hidden small samples |
| Show relationship | Scatter plot | Confusing correlation with causation |
| Show part-to-whole | Stacked bar or table | Tiny segments and privacy risk |

The chart plan should be short but explicit:

| Plan Field | Example |
|---|---|
| Business question | Which channel has the highest refund rate? |
| Metric | Refund rate = returned orders / total orders |
| Grain | One row per channel |
| Chart type | Bar chart |
| Caveat | Hide channels with fewer than 10 orders |

## 💻 Code Example

```python
import pandas as pd


REQUESTS = pd.DataFrame(
    [
        {"question": "Which region produced the most revenue?", "data_shape": "categories", "metric": "total revenue"},
        {"question": "How did orders change by month?", "data_shape": "time", "metric": "order count"},
        {"question": "Are support times usually fast or slow?", "data_shape": "distribution", "metric": "response minutes"},
        {"question": "Do discounts relate to order totals?", "data_shape": "relationship", "metric": "discount and order total"},
        {"question": "What share of tickets came from each plan?", "data_shape": "part_to_whole", "metric": "ticket share"},
    ]
)


def choose_chart(data_shape: str) -> str:
    choices = {
        "categories": "bar chart",
        "time": "line chart",
        "distribution": "histogram or box plot",
        "relationship": "scatter plot",
        "part_to_whole": "stacked bar or summary table",
    }
    try:
        return choices[data_shape]
    except KeyError as exc:
        raise ValueError(f"Unsupported data shape: {data_shape}") from exc


def build_chart_plan(requests: pd.DataFrame) -> pd.DataFrame:
    required = {"question", "data_shape", "metric"}
    missing = required.difference(requests.columns)
    if missing:
        raise ValueError(f"Missing chart-plan columns: {sorted(missing)}")

    plan = requests.copy()
    plan["recommended_chart"] = plan["data_shape"].map(choose_chart)
    plan["caveat"] = [
        "Sort bars and label units.",
        "Show the full time window used for analysis.",
        "Explain bin choices and outliers.",
        "Do not claim causation from a scatter plot alone.",
        "Suppress tiny or private segments.",
    ]
    return plan[["question", "metric", "recommended_chart", "caveat"]]


print(build_chart_plan(REQUESTS).to_string(index=False))
```

This example does not draw anything yet. That is intentional. It models the planning habit that makes the later plotting code easier to review.

## 🧾 Chart Selection Checklist

| Check | Why It Helps |
|---|---|
| Name the question | Prevents decorative charts |
| Name the metric | Prevents vague labels |
| Name the row grain | Prevents mixed totals and details |
| Name the audience | Guides how much context to include |
| Name the caveat | Builds trust before someone asks |

## ⚠️ Common Mistakes

- Choosing a chart because it looks impressive instead of because it answers a question.
- Using line charts for labels that have no natural order.
- Comparing totals without saying whether missing rows were excluded.
- Showing tiny private groups that can identify people.
- Treating a visual pattern as proof without checking the underlying data.

## 💡 Reminder

The best chart choice is usually the simplest chart that answers the question honestly.

## 🧼 Clean-Code Lens

- Write a chart plan before plotting.
- Validate required columns before calculating metrics.
- Keep metric calculation separate from chart drawing.
- Store caveats beside the chart, not in your memory.
- Use clear names like `refund_rate_by_channel` instead of `df2`.

## 🧪 Practice Tasks

1. Write three business questions for a sales dataset and choose a chart type for each.
2. Add a caveat to each chart plan, such as missing dates or small samples.
3. Create a table with columns for question, metric, chart type, and audience.
4. Review a chart you have seen online and identify the question it tries to answer.
5. Rewrite one vague chart title into a decision-focused title.

## ✅ Knowledge Check

1. Why should a chart begin with a question?
2. Which chart type usually fits ordered monthly revenue?
3. Why is a line chart a poor default for unordered categories?
4. What privacy problem can happen with tiny segments?
5. What should be stored with a chart besides the image file?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: question first, metric, grain, chart type
  WATCH: time order, category order, small private groups
END

PRACTICE
BEGIN
  PLAN: question -> metric -> chart -> caveat -> audience
  AVOID: chart choice by decoration alone
END
```

## 🔗 Resources

- [Python 3.14 `dict` documentation](https://docs.python.org/3.14/library/stdtypes.html#mapping-types-dict)
- [Python 3.14 exceptions tutorial](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas User Guide: Chart visualization](https://pandas.pydata.org/docs/user_guide/visualization.html)
- [pandas API reference: `DataFrame.plot`](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.plot.html)
- [Matplotlib quick start guide](https://matplotlib.org/stable/users/explain/quick_start.html)

## 🧭 Takeaways

- A chart is a visual answer, not a decoration.
- The question, metric, grain, and caveat should be clear before plotting.
- Honest chart selection protects both analysis quality and learner credibility.
