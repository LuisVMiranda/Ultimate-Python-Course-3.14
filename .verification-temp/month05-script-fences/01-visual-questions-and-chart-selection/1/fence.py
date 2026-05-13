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