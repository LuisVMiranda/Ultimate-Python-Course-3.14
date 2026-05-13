# Reading Workflow YAML And Job Structure

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify the major parts of a GitHub Actions workflow.
- Explain events, jobs, runners, and steps in plain language.
- Read a simple Python CI workflow without memorizing every YAML option.
- Validate a small workflow model with Python.

## 🧠 Layman Explanation

A workflow file is a recipe for an automation runner. It says when to start, what temporary machine to use, and which steps to perform.

YAML is just the format used to write the recipe. The professional skill is not memorizing indentation tricks. The professional skill is reading the recipe carefully enough to know what will run, when it will run, and what permissions it receives.

> Key mental model: workflow YAML is a checklist for a clean machine.

## 🌍 Why This Matters

Pull-request checks often fail because a workflow file says something slightly different from what the developer intended. Maybe it runs only on `push`, skips pull requests, installs dependencies in the wrong order, or runs tests before the package can import.

Being able to read workflow structure helps learners debug failures and review automation changes safely.

## 📚 Concept Walkthrough

| Workflow Part | Meaning | Question To Ask |
|---|---|---|
| `name` | Human-readable workflow name | Will reviewers recognize it? |
| `on` | Events that trigger the workflow | Does it run on pull requests? |
| `permissions` | Token permissions for the workflow | Is it least privilege? |
| `jobs` | Work grouped by purpose | Is each job focused? |
| `runs-on` | Runner operating system | Does it match the support target? |
| `steps` | Ordered commands and actions | Is the order logical? |

Here is a small workflow shape:

```yaml
name: Python checks

on:
  pull_request:
  push:
    branches: ["main"]

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: "3.14"
      - run: python -m pip install --upgrade pip
      - run: python -m pytest
```

## 💻 Code Example

This Python model checks the same structure without needing a YAML parser.

```python
from __future__ import annotations


def validate_workflow(workflow: dict[str, object]) -> list[str]:
    issues: list[str] = []

    if not workflow.get("name"):
        issues.append("workflow needs a clear name")

    events = workflow.get("on")
    if not isinstance(events, dict) or "pull_request" not in events:
        issues.append("workflow should run on pull_request")

    permissions = workflow.get("permissions")
    if permissions != {"contents": "read"}:
        issues.append("workflow should start with contents: read permissions")

    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        issues.append("workflow needs at least one job")
        return issues

    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            issues.append(f"{job_name} job must be a mapping")
            continue
        if "runs-on" not in job:
            issues.append(f"{job_name} job needs a runner")
        steps = job.get("steps")
        if not isinstance(steps, list) or not steps:
            issues.append(f"{job_name} job needs steps")

    return issues


workflow_model = {
    "name": "Python checks",
    "on": {"pull_request": None, "push": {"branches": ["main"]}},
    "permissions": {"contents": "read"},
    "jobs": {"test": {"runs-on": "ubuntu-latest", "steps": ["checkout", "setup-python", "pytest"]}},
}

print(validate_workflow(workflow_model))
```

## ⚠️ Common Mistakes

- Forgetting that indentation changes meaning in YAML.
- Running checks only after merge instead of on pull requests.
- Giving broad permissions before a workflow needs them.
- Combining unrelated deployment and test responsibilities in one beginner workflow.
- Reviewing the commands but ignoring the trigger events.

## 💡 Reminder

Read workflow files from top to bottom: when it runs, what token it has, where it runs, and what it does.

## 🧼 Clean-Code Lens

- Keep workflow names short and recognizable.
- Use focused job names such as `test`, `lint`, or `build`.
- Put setup steps before checks.
- Prefer explicit permissions over broad defaults.
- Avoid hiding complicated shell logic inside one long `run` block.

## 🧪 Practice Tasks

1. Add a second job named `lint` to the Python model.
2. Modify the model so the validator reports a missing pull-request trigger.
3. Add a check that each job name uses lowercase letters.
4. Write a one-sentence explanation of `runs-on`.
5. Compare the YAML workflow to the Python dictionary model.

## ✅ Knowledge Check

1. What does the `on` section control?
2. Why is `permissions: contents: read` a safer starting point?
3. What does `runs-on` choose?
4. Why should setup steps come before tests?
5. Why is a workflow name useful during review?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: events, pull_request, push, start workflow
END

CHECK 2
BEGIN
  KEYWORDS: least privilege, token, read-only repository contents
END

CHECK 3
BEGIN
  KEYWORDS: runner, operating system, temporary environment
END

CHECK 4
BEGIN
  KEYWORDS: dependencies, import path, command order
END

CHECK 5
BEGIN
  KEYWORDS: status checks, reviewer clarity, logs
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dictionaries](https://docs.python.org/3.14/tutorial/datastructures.html#dictionaries)
- [GitHub Actions documentation: workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [GitHub Actions documentation: building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- [actions/setup-python official README](https://github.com/actions/setup-python)

## 🧭 Takeaways

- Workflow YAML describes triggers, permissions, jobs, runners, and steps.
- The safest beginner workflow starts with narrow permissions.
- CI failures are easier to debug when each job has one clear purpose.
- Reading automation carefully is part of code review.
