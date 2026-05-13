# Refresh Cycles, Caching, And Performance Budgets

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how dashboard refresh cycles affect trust and cost.
- Use an input fingerprint to skip unnecessary rebuilds.
- Record refresh metadata for a dashboard artifact.
- Set a simple performance budget for a Python dashboard script.
- Identify when a dashboard needs a lighter calculation path.

## 🧠 Layman Explanation

Refreshing a dashboard is like restocking a shelf. Doing it too rarely leaves stale information. Doing it every minute when nothing changed wastes labor. A good refresh cycle matches the decision, the data arrival pattern, and the cost of rebuilding.

> Key mental model: refresh only as often as the decision needs, and prove what data the dashboard used.

## 🌍 Why This Matters

Analysts often inherit dashboards that recalculate everything every time someone opens a page. That can be slow, expensive, and brittle. Before introducing queues, databases, or cloud services, learners should understand the lightweight pattern: fingerprint the input, skip work when nothing changed, and record metadata.

This lesson uses `hashlib`, `json`, and `time.perf_counter` from the Python standard library.

## 📚 Concept Walkthrough

| Concern | Lightweight Technique | Professional Benefit |
|---|---|---|
| Freshness | Store `generated_at` and source date | Readers know recency |
| Repeat cost | Hash the input file | Skip unchanged rebuilds |
| Runtime | Measure elapsed seconds | Detect slow growth |
| Budget | Set a maximum duration | Avoid surprise refresh failures |
| Evidence | Write metadata JSON | Support review and debugging |

A performance budget is not a guarantee. It is a line that tells you when to investigate.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


def file_fingerprint(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_existing_metadata(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def build_summary(input_csv: Path, output_dir: Path, max_seconds: float = 2.0) -> str:
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = output_dir / "refresh-metadata.json"
    fingerprint = file_fingerprint(input_csv)
    previous = read_existing_metadata(metadata_path)

    if previous.get("input_sha256") == fingerprint:
        return "skipped"

    started = time.perf_counter()
    frame = pd.read_csv(input_csv)
    summary = frame.groupby("channel", as_index=False).agg(visits=("visits", "sum"), signups=("signups", "sum"))
    summary.to_csv(output_dir / "channel-summary.csv", index=False)
    elapsed = time.perf_counter() - started

    metadata = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_file": input_csv.name,
        "input_sha256": fingerprint,
        "row_count": int(len(frame)),
        "elapsed_seconds": round(elapsed, 4),
        "performance_budget_seconds": max_seconds,
        "budget_status": "ok" if elapsed <= max_seconds else "over_budget",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return str(metadata["budget_status"])
```

The function does not guess whether the dashboard is fresh. It records evidence that another person or test can inspect.

## ⚠️ Common Mistakes

- Refreshing constantly because "newer is always better."
- Not recording which input file produced the dashboard.
- Optimizing code before measuring it.
- Keeping raw private rows in cache files.
- Ignoring slow refreshes until users stop trusting the dashboard.

## 💡 Reminder

Performance work starts with measurement and a business reason, not with clever code.

## 🧼 Clean-Code Lens

- Keep fingerprinting separate from metric calculation.
- Store metadata in JSON so tests and other tools can read it.
- Use UTC timestamps for machine-readable refresh evidence.
- Make the performance budget explicit.
- Cache aggregate artifacts, not sensitive raw records.

## 🧪 Practice Tasks

1. Add `source_row_count` and `summary_row_count` to the metadata.
2. Add a `force` option that rebuilds even when the fingerprint matches.
3. Write a test that a second run returns `skipped`.
4. Add a warning when `budget_status` is `over_budget`.
5. Explain how often this dashboard should refresh for a weekly manager review.

## ✅ Knowledge Check

1. Why is refresh frequency a product decision, not only a technical decision?
2. What does a file fingerprint help the dashboard builder know?
3. Why is `time.perf_counter` useful for performance checks?
4. Why should metadata be written beside dashboard artifacts?
5. What should you investigate when a dashboard is over budget?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: decision timing, changed input, elapsed measurement, evidence file, slow calculation path
  WATCH: over-budget is an investigation signal
END

PRACTICE
BEGIN
  ADD: row counts, force flag, skipped test, over-budget warning
  DECIDE: refresh cadence from audience need
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [pandas user guide: Scaling to large datasets](https://pandas.pydata.org/pandas-docs/stable/user_guide/scale.html)

## 🧭 Takeaways

- Dashboard freshness should match the decision and data arrival pattern.
- Fingerprints and metadata make refresh behavior auditable.
- Performance budgets help lightweight dashboards stay lightweight.
