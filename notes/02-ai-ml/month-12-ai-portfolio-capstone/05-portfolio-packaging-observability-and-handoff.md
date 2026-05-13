# Portfolio Packaging, Observability, And Handoff

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Package AI capstone evidence into a readable handoff report.
- Record privacy-preserving observability data.
- Separate demo instructions from production-readiness claims.
- Explain limitations, risks, and next steps clearly.
- Build portfolio artifacts that reviewers can inspect quickly.

## 🧠 Layman Explanation

Finishing the code is not the same as finishing the project. A reviewer needs to know what the app does, how to run it, what evidence supports it, and where it is still weak.

Packaging is the act of turning your working files into a story a teammate can inspect. Observability is the small trail of facts that shows what happened when the app ran.

> Key mental model: a portfolio handoff should make the project easy to run, easy to judge, and hard to overclaim.

## 🌍 Why This Matters

AI projects are easy to oversell. A professional handoff says exactly what was built, what was measured, what was not measured, and what should happen before any production use.

For this capstone, a useful handoff includes the project brief, architecture summary, evaluation results, privacy notes, monitoring sample, demo instructions, and next steps.

## 📚 Concept Walkthrough

| Artifact | What It Shows | Reviewer Question It Answers |
|---|---|---|
| README | How to understand and run the project | What is this? |
| Evaluation report | Which cases passed or failed | Did you test it? |
| Monitoring sample | What the app records | Does it observe safely? |
| Risk register | Known weaknesses | Are you honest about gaps? |
| Demo transcript | Example behavior | What does it look like in use? |

Observability should help debugging and review without collecting unnecessary private text.

## 💻 Code Example

```python
from dataclasses import dataclass, asdict
import json
from pathlib import Path


@dataclass(frozen=True)
class EvaluationSummary:
    total_cases: int
    passed_cases: int
    failed_cases: int


@dataclass(frozen=True)
class MonitoringSummary:
    requests_seen: int
    refusals: int
    redactions: int
    raw_text_stored: bool


@dataclass(frozen=True)
class HandoffReport:
    project_name: str
    demo_command: str
    evaluation: EvaluationSummary
    monitoring: MonitoringSummary
    known_limits: list[str]
    next_steps: list[str]


def build_handoff_report() -> HandoffReport:
    return HandoffReport(
        project_name="Support Knowledge Assistant",
        demo_command="uv run --python 3.14 python app.py",
        evaluation=EvaluationSummary(total_cases=8, passed_cases=8, failed_cases=0),
        monitoring=MonitoringSummary(
            requests_seen=8,
            refusals=2,
            redactions=3,
            raw_text_stored=False,
        ),
        known_limits=[
            "keyword retrieval is a learning baseline, not semantic search",
            "fake assistant is deterministic and does not measure real model variance",
            "redaction handles simple patterns only",
        ],
        next_steps=[
            "add semantic retrieval behind the same retriever boundary",
            "expand evaluation cases with real approved help articles",
            "review privacy rules before using real user text",
        ],
    )


def write_report(report: HandoffReport, path: Path) -> None:
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")


if __name__ == "__main__":
    output_path = Path("capstone-handoff-example.json")
    write_report(build_handoff_report(), output_path)
    print(output_path.read_text(encoding="utf-8"))
    output_path.unlink()
```

The report is not marketing copy. It is a compact record of evidence and limits.

## ⚠️ Common Mistakes

- Writing a README that describes features but not how to run verification.
- Hiding failed or missing evaluation cases.
- Including raw user examples in screenshots or logs.
- Claiming production readiness without deployment, security review, access control, monitoring, backup, and incident plans.
- Forgetting to explain why simple design choices were intentional.

## 💡 Reminder

Portfolio packaging should make the project easier to review, not louder.

## 🧼 Clean-Code Lens

- Keep reports structured and reproducible.
- Store commands and results exactly enough to rerun.
- Keep monitoring summaries aggregate.
- Put limitations near the evidence, not in a hidden footnote.
- Make next steps concrete and ordered.

## 🧪 Practice Tasks

1. Draft a README outline for the capstone.
2. Add two monitoring fields that help debugging without storing raw text.
3. Write three known limitations for a local fake-model prototype.
4. Convert an evaluation result into a short handoff summary.
5. Add one "before production" checklist item.

## ✅ Knowledge Check

1. Why is a handoff report different from a feature list?
2. What should a reviewer learn from a monitoring sample?
3. Why should raw user text stay out of portfolio screenshots?
4. What makes a limitation useful instead of embarrassing?
5. Why should demo commands and verification commands be explicit?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  COMPARE: evidence, commands, limits, next steps
END

QUESTION 2
BEGIN
  INCLUDE: status, counts, latency or refusal facts, privacy behavior
END

QUESTION 3
BEGIN
  WATCH: privacy leak, consent, unnecessary retention
END

QUESTION 4
BEGIN
  MAKE: specific, actionable, tied to next step
END

QUESTION 5
BEGIN
  SUPPORT: reproducibility, reviewer trust, future maintenance
END
```

## 🔗 Resources

- [Official Python documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python documentation: logging](https://docs.python.org/3.14/library/logging.html)
- [OpenAI documentation: Production best practices](https://platform.openai.com/docs/guides/production-best-practices)

## 🧭 Takeaways

- A portfolio project needs evidence, not just output.
- Observability should be useful and privacy-preserving.
- Honest limitations make the project more credible.
