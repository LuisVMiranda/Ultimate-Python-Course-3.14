# Capstone Scope and Operator Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define what a DevOps capstone tool should and should not do.
- Write an operator contract for inputs, outputs, safety limits, and evidence.
- Model operational results with small data structures.
- Explain why portfolio projects need clear non-goals.

## 🧠 Layman Explanation

A capstone is like a small work sample for a job interview. It should not try to prove that you can do everything. It should prove that you can build one useful thing with professional boundaries.

For this month, the useful thing is a cloud operations toolkit. It will not connect to real cloud accounts. It will read local fixture files that look like cloud data, validate them, summarize status, redact sensitive text, and write evidence that another operator can inspect.

> Key mental model: a portfolio operations tool earns trust by saying exactly what it reads, what it writes, and what it refuses to touch.

## 🌍 Why This Matters

Junior DevOps and platform candidates often show scripts that "work on my machine" but do not communicate scope. Professional reviewers look for different signals: clear boundaries, predictable output, testable logic, safe defaults, and handoff notes.

An operator contract is the promise your tool makes to the person running it. It answers questions before the command is executed.

## 📚 Concept Walkthrough

| Contract Area | Plain Meaning | Capstone Decision |
|---|---|---|
| Inputs | What the tool reads | Local JSON fixtures and text logs |
| Outputs | What the tool writes | Markdown report, JSON report, optional ZIP bundle |
| Side effects | What changes on disk | Only generated output folders |
| Refusals | What the tool rejects | Missing files, escaping paths, unsafe output locations |
| Evidence | What proves the run | Deterministic report and bundle manifest |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OperatorContract:
    input_dir: Path
    output_dir: Path
    environment: str
    timeout_seconds: int
    write_bundle: bool


def validate_contract(contract: OperatorContract) -> list[str]:
    errors: list[str] = []
    input_root = contract.input_dir.resolve()
    output_root = contract.output_dir.resolve()

    if not contract.input_dir.exists():
        errors.append("input directory does not exist")
    if contract.environment not in {"dev", "staging", "prod-preview"}:
        errors.append("environment must be dev, staging, or prod-preview")
    if contract.timeout_seconds < 1 or contract.timeout_seconds > 120:
        errors.append("timeout must be between 1 and 120 seconds")
    if output_root == input_root or input_root in output_root.parents:
        errors.append("output directory must not be inside input directory")
    if output_root.anchor != input_root.anchor:
        errors.append("input and output should stay on the same filesystem anchor")

    return errors


def describe_contract(contract: OperatorContract) -> str:
    bundle_mode = "with evidence bundle" if contract.write_bundle else "reports only"
    return (
        f"Run {contract.environment} operations review from "
        f"{contract.input_dir} into {contract.output_dir} ({bundle_mode})."
    )


if __name__ == "__main__":
    contract = OperatorContract(
        input_dir=Path("fixtures/cloud-ops"),
        output_dir=Path(".generated/cloud-ops-report"),
        environment="staging",
        timeout_seconds=30,
        write_bundle=True,
    )
    print(describe_contract(contract))
    print(validate_contract(contract))
```

This example does not run cloud operations. It only describes and validates the planned run. That is intentional. Scope clarity comes before implementation.

## ⚠️ Common Mistakes

- Calling the project a cloud toolkit while hiding that it only uses local fixtures.
- Letting the output folder live inside the input folder, which can make reruns review generated files.
- Treating production-like names as permission to touch real production systems.
- Accepting any environment name and then producing confusing reports.
- Starting with CLI parsing before deciding the operator contract.

## 💡 Reminder

A good capstone is honest. Local, fake, and bounded is stronger than pretending to operate real infrastructure.

## 🧼 Clean-Code Lens

- Use a small data object for the contract.
- Validate before collecting or writing evidence.
- Return errors as data so tests can inspect them.
- Keep environment names explicit.
- Make generated paths easy to delete and recreate.

## 🧪 Practice Tasks

1. Add an `owner` field to the contract and reject empty owners.
2. Add a `max_resources` field and require it to be between 1 and 500.
3. Change `describe_contract()` so it never prints absolute private paths.
4. Add a rule that `prod-preview` requires `write_bundle=True`.
5. Write three test cases for invalid contracts.

## ✅ Knowledge Check

1. Why should a portfolio operations tool state its non-goals?
2. What is the risk of writing output inside the input folder?
3. Why is an environment allowlist safer than accepting any string?
4. What does the operator contract protect before the tool runs?
5. Why should validation return inspectable data instead of only printing messages?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: honesty, scope, rerun safety, allowlist, validation before action
  WATCH: do not claim live cloud behavior when using local fixtures
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Google Site Reliability Engineering: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/)

## 🧭 Takeaways

- A capstone should prove professional judgment, not just feature count.
- Operator contracts turn vague scripts into reviewable tools.
- Local fixtures are enough to demonstrate safe DevOps thinking.
