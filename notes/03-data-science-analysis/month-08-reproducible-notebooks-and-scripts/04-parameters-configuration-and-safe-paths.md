# Parameters Configuration And Safe Paths

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why configuration belongs outside the analysis logic.
- Load a small JSON configuration file safely.
- Validate input and output paths against an allowed project directory.
- Use parameters without allowing accidental private exports.
- Design rerunnable reports for multiple months or teams.

## 🧠 Layman Explanation

Configuration is the control panel for a report. Instead of editing code every time the month or output folder changes, you change a small settings file or command-line option.

Safe paths are the guardrails. They keep the report from reading a random private file or writing results into the wrong folder.

> Key mental model: parameters should change the run, not rewrite the program.

## 🌍 Why This Matters

Analysts often rerun the same report for a different month, region, client, team, or environment. If those choices are buried inside code, mistakes are easy and review is hard. Clear configuration improves repeatability, but it also creates risk: a bad path, broad export, or unreviewed filter can leak data or overwrite files.

Professional pipelines make the allowed input and output areas explicit.

## 📚 Concept Walkthrough

| Configuration Choice | Good Use | Risk To Control |
|---|---|---|
| Input file | Select a dated export | Reading private or wrong files |
| Output directory | Choose report destination | Overwriting unrelated artifacts |
| Month filter | Refresh a period | Accidentally mixing periods |
| Public label | Name report safely | Revealing client or user identity |
| Threshold | Control warnings | Hiding bad performance with weak settings |

Configuration should be small, typed, validated, and easy to print in the metadata.

## 💻 Code Example

```python
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReportConfig:
    input_csv: Path
    output_dir: Path
    month: str
    public_label: str
    minimum_ticket_count: int


def require_inside(base_dir: Path, candidate: Path) -> Path:
    base = base_dir.resolve()
    resolved = candidate.resolve()
    if not resolved.is_relative_to(base):
        raise ValueError(f"Path must stay inside {base}.")
    return resolved


def load_config(config_path: Path, project_dir: Path) -> ReportConfig:
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    required = {"input_csv", "output_dir", "month", "public_label", "minimum_ticket_count"}
    missing = required.difference(raw)
    if missing:
        raise ValueError(f"Missing config key(s): {', '.join(sorted(missing))}")

    minimum_ticket_count = int(raw["minimum_ticket_count"])
    if minimum_ticket_count < 1:
        raise ValueError("minimum_ticket_count must be at least 1.")

    public_label = str(raw["public_label"]).strip()
    if not public_label:
        raise ValueError("public_label cannot be blank.")

    return ReportConfig(
        input_csv=require_inside(project_dir, project_dir / str(raw["input_csv"])),
        output_dir=require_inside(project_dir, project_dir / str(raw["output_dir"])),
        month=str(raw["month"]),
        public_label=public_label,
        minimum_ticket_count=minimum_ticket_count,
    )
```

The path check resolves both the project directory and the candidate path. That prevents a configuration file from quietly pointing outside the allowed workspace.

## ⚠️ Common Mistakes

- Letting configuration point to any absolute path on the machine.
- Using config values without type conversion or range checks.
- Storing secrets, tokens, or private customer names in a report config.
- Editing source code for every report month.
- Writing output files before validating every setting.

## 💡 Reminder

Configuration is user input. Treat it as useful, but untrusted, until the code checks it.

## 🧼 Clean-Code Lens

- Use a dataclass for stable configuration shape.
- Validate paths before reading or writing.
- Keep public labels separate from private dataset names.
- Fail early when required settings are missing.
- Record final settings in metadata so reruns are auditable.

## 🧪 Practice Tasks

1. Add an `allowed_months` validation rule.
2. Add a `report_slug` setting that only permits lowercase letters, numbers, and hyphens.
3. Add a test for a path that tries to escape with `..`.
4. Add an optional `team_filter` setting.
5. Write a metadata dictionary from the loaded configuration.

## ✅ Knowledge Check

1. Why is configuration better than editing code for every report run?
2. Why should path values be treated as untrusted input?
3. What does `Path.resolve()` help with?
4. Why should public labels avoid private names?
5. Why should configuration be recorded in report metadata?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: repeatability, path safety, absolute normalization, privacy, audit trail
  WATCH: secrets and private machine paths
END

PRACTICE
BEGIN
  ADD: month allowlist, slug check, escape test, team filter, metadata
  KEEP: project boundary validation first
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [pandas IO tools documentation](https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html)

## 🧭 Takeaways

- Configuration makes one analysis reusable for many runs.
- Safe path checks protect files, privacy, and report integrity.
- A reproducible report should record the settings that shaped it.
