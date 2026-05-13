# Color, Annotation, Accessibility, And Privacy

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use color to support meaning instead of decoration.
- Add annotations that explain the point of a chart.
- Make charts more readable for different audiences.
- Avoid labels and segments that leak private information.
- Build chart metadata that travels with the image.

## 🧠 Layman Explanation

Color and labels are like road signs. Good signs help the reader get where they need to go. Too many signs create noise.

Use color to highlight the one thing the reader should notice. Use annotations to explain why that thing matters. Use privacy rules to decide what should not appear at all.

> Key mental model: a chart should guide attention without exposing people or overstating the story.

## 🌍 Why This Matters

In real work, charts are copied into slides, tickets, dashboards, and emails. Once shared, they can travel far beyond the original notebook. That makes accessibility and privacy part of the chart design, not a final polish step.

Good chart packs include metadata: source, metric definition, filters, suppression rules, and caveats.

## 📚 Concept Walkthrough

| Design Choice | Good Use | Risk |
|---|---|---|
| Color | Highlight one status or category | Rainbow clutter |
| Annotation | Explain a meaningful point | Too much text on chart |
| Axis label | Define metric and unit | Ambiguous numbers |
| Chart title | State the takeaway carefully | Overclaiming |
| Metadata | Preserve context | Image shared without caveats |

## 💻 Code Example

```python
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


CHANNELS = pd.DataFrame(
    [
        {"channel": "Search", "orders": 120, "refund_rate": 0.04},
        {"channel": "Email", "orders": 88, "refund_rate": 0.08},
        {"channel": "Partner", "orders": 34, "refund_rate": 0.12},
        {"channel": "VIP Referral", "orders": 4, "refund_rate": 0.25},
    ]
)


def public_refund_summary(channels: pd.DataFrame, minimum_orders: int = 10) -> pd.DataFrame:
    required = {"channel", "orders", "refund_rate"}
    missing = required.difference(channels.columns)
    if missing:
        raise ValueError(f"Missing channel columns: {sorted(missing)}")

    data = channels.copy()
    data["orders"] = pd.to_numeric(data["orders"], errors="raise")
    data["refund_rate"] = pd.to_numeric(data["refund_rate"], errors="raise")
    if ((data["refund_rate"] < 0) | (data["refund_rate"] > 1)).any():
        raise ValueError("Refund rates must be between 0 and 1.")

    return data.loc[data["orders"] >= minimum_orders].sort_values("refund_rate", ascending=False)


def save_refund_chart(summary: pd.DataFrame, output_path: Path) -> dict[str, object]:
    colors = ["#D95F02" if rate >= 0.10 else "#4C78A8" for rate in summary["refund_rate"]]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(summary["channel"], summary["refund_rate"] * 100, color=colors)
    ax.set_title("Partner channel has the highest reviewed refund rate")
    ax.set_xlabel("Acquisition channel")
    ax.set_ylabel("Refund rate (%)")
    ax.set_ylim(0, max(15, float(summary["refund_rate"].max() * 120)))
    ax.grid(axis="y", alpha=0.25)

    highest = summary.iloc[0]
    ax.annotate(
        f"{highest['refund_rate']:.0%} refund rate",
        xy=(0, highest["refund_rate"] * 100),
        xytext=(0.4, highest["refund_rate"] * 100 + 2),
        arrowprops={"arrowstyle": "->", "color": "#333333"},
    )
    ax.text(
        0.01,
        -0.24,
        "Caveat: channels with fewer than 10 orders are suppressed.",
        transform=ax.transAxes,
        fontsize=9,
    )
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=140)
    plt.close(fig)

    return {
        "file": str(output_path),
        "metric": "refund_rate = refunded orders / total orders",
        "suppression_rule": "Hide channels with fewer than 10 orders.",
        "caveat": "High refund rate may reflect product mix, sample size, or channel quality.",
    }


safe_summary = public_refund_summary(CHANNELS)
metadata = save_refund_chart(safe_summary, Path("chart_output/refund_rate_by_channel.png"))
print(metadata)
```

The chart highlights only the high-refund channel. The tiny VIP Referral segment is suppressed so the chart does not turn a four-order group into a public conclusion.

## 🧩 Accessibility And Privacy Review

| Review Area | Question |
|---|---|
| Color | Can the chart still work if printed in grayscale? |
| Text | Are labels readable without guessing? |
| Annotation | Does the note explain the main point? |
| Privacy | Are small or identifying groups suppressed? |
| Metadata | Can someone understand the chart outside the notebook? |

## ⚠️ Common Mistakes

- Using many bright colors without meaning.
- Letting a chart title overstate causation.
- Annotating every bar until nothing stands out.
- Publishing labels that contain names, emails, locations, or rare groups.
- Sharing chart images without metric definitions or caveats.

## 💡 Reminder

Design choices are part of analysis quality. They can clarify the truth or distort it.

## 🧼 Clean-Code Lens

- Store suppression rules in code and metadata.
- Use color constants intentionally.
- Keep chart titles specific but careful.
- Avoid private labels in public visuals.
- Return metadata from chart functions for reports and tests.

## 🧪 Practice Tasks

1. Change the highlight threshold from 10% to 8% and update the caveat.
2. Add an annotation that explains the suppression rule.
3. Rewrite the title so it is less dramatic and more precise.
4. Add a check that rejects negative order counts.
5. Create a metadata dictionary for one chart you built earlier.

## ✅ Knowledge Check

1. What should color do in a professional chart?
2. Why can chart titles be risky?
3. What private information should not appear in public labels?
4. Why should chart metadata include metric definitions?
5. What is a suppression rule?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: color meaning, careful title, private labels, metadata
  WATCH: small groups, names, emails, overclaiming
END

PRACTICE
BEGIN
  UPDATE: threshold and caveat together
  RETURN: chart metadata with rule and metric
END
```

## 🔗 Resources

- [Python 3.14 `dict` documentation](https://docs.python.org/3.14/library/stdtypes.html#mapping-types-dict)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pandas User Guide: Chart visualization](https://pandas.pydata.org/docs/user_guide/visualization.html)
- [Matplotlib quick start guide](https://matplotlib.org/stable/users/explain/quick_start.html)
- [Matplotlib pyplot tutorial](https://matplotlib.org/stable/tutorials/pyplot.html)

## 🧭 Takeaways

- Color should guide attention, not decorate every category.
- Annotations and metadata help a chart survive outside the notebook.
- Privacy rules belong in chart code and chart narrative.
