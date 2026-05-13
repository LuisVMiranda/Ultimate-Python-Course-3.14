# Failure Triage, Flaky Tests And Release Readiness

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read a failed pipeline as evidence instead of noise.
- Separate real regressions from flaky test symptoms.
- Create a simple triage report for failed gates.
- Explain why release readiness needs more than one green run.

## 🧠 Layman Explanation

A failed pipeline is like a smoke alarm. Sometimes it points to a real fire. Sometimes the sensor is faulty. You still investigate before ignoring it.

> Key mental model: a flaky test is not harmless; it is a broken signal that trains the team to distrust automation.

Release readiness means the project has enough evidence to ship responsibly. Passing unit tests are part of that evidence, not the whole story.

## 🌍 Why This Matters

Teams lose time when CI failures are vague. They lose safety when failures are ignored. A professional DevOps habit is to classify failures, save useful evidence, and make the next action obvious.

| Failure Type | Example | First Triage Question |
|---|---|---|
| Code regression | Assertion fails after a logic change | What behavior changed? |
| Environment failure | Tool not installed on runner | What assumption differs from local setup? |
| Flaky test | Same commit passes and fails | What timing, randomness, or shared state exists? |
| Security block | Secret scan or permission review fails | What data or permission created risk? |

## 📚 Concept Walkthrough

Good triage starts with facts:

- failing gate name;
- command that ran;
- exit code;
- short log excerpt;
- changed area of the project;
- first suspected category;
- next owner or next action.

Do not mark a test as flaky just because it failed once. Look for repeated behavior on the same commit, time-sensitive assertions, shared mutable state, random inputs without seeds, network calls, or file-order assumptions.

## 💻 Code Example

This example classifies a pipeline failure from structured evidence.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class GateFailure:
    gate: str
    exit_code: int
    log_excerpt: str
    same_commit_failed_before: bool


def classify_failure(failure: GateFailure) -> str:
    log = failure.log_excerpt.lower()
    if "permission" in log or "secret" in log:
        return "security-review"
    if "timed out" in log or failure.exit_code == 124:
        return "timeout-or-environment"
    if failure.same_commit_failed_before and ("random" in log or "order" in log):
        return "possible-flaky-test"
    if failure.exit_code != 0:
        return "probable-regression"
    return "needs-human-review"


def triage_summary(failure: GateFailure) -> str:
    category = classify_failure(failure)
    return f"{failure.gate}: {category}; inspect command logs and changed files next"


if __name__ == "__main__":
    failure = GateFailure(
        gate="unit-tests",
        exit_code=1,
        log_excerpt="AssertionError: expected sorted order",
        same_commit_failed_before=True,
    )
    print(triage_summary(failure))
```

## ⚠️ Common Mistakes

- Rerunning failures without recording what changed.
- Calling a failure flaky because it is inconvenient.
- Releasing from a green run that skipped required gates.
- Saving huge logs instead of concise failure evidence.

## 💡 Reminder

Your goal is not to make the pipeline green. Your goal is to make the project trustworthy.

## 🧼 Clean-Code Lens

- Store failure evidence in small structured records.
- Keep classification rules simple and reviewable.
- Never hide a failing required gate behind a warning.
- Document manual release checks beside automated checks.

## 🧪 Practice Tasks

1. Write three signs that a test may be flaky.
2. Add a `changed_files` field to the failure record.
3. Create a release-readiness checklist with five evidence items.
4. Explain when rerunning a failed gate is reasonable.

## ✅ Knowledge Check

1. Why is a flaky test a project risk?
2. What evidence should a triage report include?
3. Why should a failed security gate block release?
4. What is the danger of chasing a green run only?
5. How can structured summaries reduce debugging time?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: broken signal, team trust, repeated failures
  CONSIDER: gate, command, exit code, log excerpt, next action
  WATCH: release needs required gates and human review where appropriate
  WATCH: structured evidence reduces guessing
END
```

## 🔗 Resources

- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [GitHub Actions: Viewing workflow run history](https://docs.github.com/en/actions/monitoring-and-troubleshooting-workflows/viewing-workflow-run-history)

## 🧭 Takeaways

- A failed gate is evidence to classify, not noise to silence.
- Flaky tests damage trust in every pipeline result.
- Release readiness combines automated checks, artifacts, and human judgment.
