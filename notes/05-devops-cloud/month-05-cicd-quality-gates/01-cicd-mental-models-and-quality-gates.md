# CI/CD Mental Models And Quality Gates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain continuous integration and continuous delivery in everyday language.
- Describe jobs, stages, runners, gates, and artifacts.
- Choose quality gates that match real project risk.
- Avoid treating a pipeline as a magic approval stamp.

## 🧠 Layman Explanation

A CI pipeline is like a checklist that a team agrees to run every time the project changes. It does not make the code good by itself. It makes important checks repeatable, visible, and harder to forget.

> Key mental model: a quality gate is a repeatable question the project must answer before the team trusts a change.

CI means continuous integration: frequently merging and testing changes. CD can mean continuous delivery or continuous deployment. Delivery prepares a releasable package. Deployment pushes it into an environment. Beginners should keep those ideas separate because the safety expectations are different.

## 🌍 Why This Matters

In real DevOps work, a broken pipeline can block a team, hide a bad change, leak secrets, or deploy something that was never properly tested. A professional pipeline is small enough to understand, strict enough to matter, and explicit about what it does not prove.

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Pipeline | Ordered automation workflow | Run tests and checks after a change |
| Job | One unit of work on a runner | Test Python 3.14 on Linux |
| Runner | Machine that executes the job | Hosted CI VM or internal worker |
| Gate | Required check before progress | Unit tests must pass |
| Artifact | Saved output from a run | Test report, coverage summary, build file |

## 📚 Concept Walkthrough

A useful quality gate has a purpose, an owner, a command, a timeout, a failure signal, and a known blind spot. For example, a test gate might prove that the current unit tests pass, but it does not prove the product has enough tests.

Start with the gates that protect the project from common failures:

- unit tests for logic;
- static review for workflow files;
- dependency review for risky packages;
- secret scanning and redaction rules;
- container or package build checks;
- release evidence before deployment.

## 💻 Code Example

This example models gates as data and produces a review summary. It does not contact a CI provider.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class QualityGate:
    name: str
    command: str
    required: bool
    timeout_minutes: int
    protects_against: str


def review_gates(gates: list[QualityGate]) -> list[str]:
    findings: list[str] = []
    required_names = {gate.name for gate in gates if gate.required}

    if "unit-tests" not in required_names:
        findings.append("BLOCKER: unit-tests must be required")

    for gate in gates:
        if gate.timeout_minutes <= 0 or gate.timeout_minutes > 20:
            findings.append(f"REVIEW: {gate.name} needs a bounded timeout")
        if "secret" in gate.command.lower():
            findings.append(f"REVIEW: {gate.name} command may expose secrets")

    return findings or ["OK: gate set is reviewable"]


if __name__ == "__main__":
    gates = [
        QualityGate("unit-tests", "python -m unittest discover", True, 10, "logic regressions"),
        QualityGate("workflow-review", "python tools/review_workflow.py", True, 5, "unsafe CI config"),
    ]
    for line in review_gates(gates):
        print(line)
```

## ⚠️ Common Mistakes

- Making every gate optional because the team wants green checks quickly.
- Adding slow gates without deciding when they should run.
- Saving large artifacts that include private paths, tokens, or customer-like data.
- Confusing "tests passed" with "the system is production-ready."

## 💡 Reminder

Use gates to make trust visible. A pipeline should show what was checked, what failed, and what still needs human judgment.

## 🧼 Clean-Code Lens

- Represent gates with clear data instead of scattered comments.
- Keep commands explicit and reviewable.
- Put risky checks near the change they protect.
- Write failure messages that tell a teammate what to inspect next.

## 🧪 Practice Tasks

1. List three gates you would require for a Python CLI project.
2. Add a `lint` gate to the example and decide whether it should be required.
3. Write one blind spot for each gate.
4. Explain why deployment should not happen automatically after the first passing test run.

## ✅ Knowledge Check

1. What is the difference between continuous integration and deployment?
2. Why should every required gate have a clear failure signal?
3. What is one risk of saving artifacts without review?
4. Why is a passing pipeline not the same as a production approval?
5. Which gate would you require first for a new Python project and why?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: CI checks changes, deployment changes environments
  CONSIDER: required gate, command, timeout, failure evidence
  WATCH: artifacts can leak paths, logs, tokens, datasets
  WATCH: tests prove selected behavior only
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [GitHub Actions: Understanding workflows](https://docs.github.com/en/actions/using-workflows/about-workflows)
- [GitHub Actions: Security hardening](https://docs.github.com/en/actions/security-guides/security-hardening-for-github-actions)

## 🧭 Takeaways

- CI/CD is a trust system, not just automation.
- Quality gates should be required, bounded, and understandable.
- Artifacts and logs need the same privacy thinking as application output.
