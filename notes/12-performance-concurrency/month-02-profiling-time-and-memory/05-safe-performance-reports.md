# 05 - Safe Performance Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write performance reports that are useful and privacy-safe.
- Redact local paths and sensitive-looking values from report text.
- Separate observation, interpretation, and recommendation.
- Explain the security risks of careless profiling artifacts.

## 🧠 Layman Explanation

A performance report is not just a pile of profiler output. It is a short technical story: what you measured, what you saw, what it may mean, and what you recommend next.

It also needs boundaries. Profiler output can reveal local file paths, project names, function names, environment details, or data values. A professional report shares enough evidence without leaking unnecessary information.

> Mental model: a safe report gives reviewers the evidence they need, not every detail your machine exposed.

## 🌍 Why This Matters

Teams often paste profiler output into pull requests, tickets, chat threads, and public portfolio writeups. That can accidentally expose usernames, internal folders, customer-like records, secrets in command lines, or private project structure.

Good reports are useful because they are concise, reproducible, and careful.

## 📚 Concept Walkthrough

| Report Part | Purpose | Safe Habit |
|---|---|---|
| Workload | Names what was measured | Use fictional or approved data |
| Evidence | Shows profile or memory findings | Redact local paths when sharing |
| Interpretation | Explains likely meaning | Avoid certainty beyond evidence |
| Recommendation | Suggests next action | Make one measurable change |

## 💻 Code Example

This example sanitizes simple report lines before sharing them.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    area: str
    observation: str
    recommendation: str


def redact_local_path(text: str, project_root: Path) -> str:
    root_text = str(project_root)
    return text.replace(root_text, "<project-root>")


def build_safe_report(findings: list[Finding], project_root: Path) -> str:
    if not findings:
        raise ValueError("at least one finding is required")
    lines = [
        "Performance Report",
        "==================",
        "Workload: fictional support-ticket report with 5,000 local rows.",
        "Limit: measurements are local observations from one development machine.",
        "",
    ]
    for index, finding in enumerate(findings, start=1):
        observation = redact_local_path(finding.observation, project_root)
        lines.extend(
            [
                f"{index}. Area: {finding.area}",
                f"   Observation: {observation}",
                f"   Recommendation: {finding.recommendation}",
            ]
        )
    return "\n".join(lines)


def main() -> None:
    root = Path.cwd()
    findings = [
        Finding(
            area="status summary",
            observation=f"{root}\\support_report.py:41 used the highest cumulative time",
            recommendation="measure a dictionary-based grouping refactor next",
        )
    ]
    print(build_safe_report(findings, root))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Sharing raw profiler output publicly | May reveal paths and structure | Redact before sharing |
| Mixing evidence with opinion | Reviewers cannot tell what was measured | Use separate labels |
| Recommending a rewrite too early | Increases risk | Suggest one measurable change |
| Hiding limits | Creates false confidence | State workload and environment limits |

## 💡 Reminder

A performance report should be boring in the best way: clear, bounded, reproducible, and safe to share.

## 🧼 Clean-Code Lens

- Put report building in a pure function.
- Validate that findings are present.
- Redact local path prefixes before sharing.
- Use plain labels for observation and recommendation.
- Keep recommendations small enough to verify.

## 🧪 Practice Tasks

1. Add a second finding for memory allocations.
2. Add a `Risk:` line that explains what could go wrong if the finding is ignored.
3. Redact a fake user folder from the observation text.
4. Rewrite an overconfident recommendation into a measurable next step.

## ✅ Knowledge Check

1. Why can raw profiler output be sensitive?
2. What is the difference between observation and interpretation?
3. Why should workload limits appear in the report?
4. Why is one measurable recommendation safer than a broad rewrite?
5. What should be redacted before sharing a report outside the local team?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: memory finding, risk wording, path prefix, smaller recommendation
  WATCH: keep evidence useful while removing unnecessary local details
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: paths and structure, measured vs inferred, scope, verification, local/private data
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Standard Library: The Python Profilers](https://docs.python.org/3.14/library/profile.html)
- [Python 3.14 Standard Library: `tracemalloc`](https://docs.python.org/3.14/library/tracemalloc.html)

## 🧭 Takeaways

- Performance reports are communication tools.
- Raw profiler output can leak local details.
- Observation, interpretation, and recommendation should be distinct.
- Limits make reports more trustworthy.
- Safe reports are easier to review and repeat.

