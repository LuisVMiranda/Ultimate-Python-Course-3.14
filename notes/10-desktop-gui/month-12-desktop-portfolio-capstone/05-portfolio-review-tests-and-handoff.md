# Portfolio Review, Tests, And Handoff

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Review a desktop capstone before presenting it.
- Write deterministic tests for model, repository, and presentation behavior.
- Separate automated checks from manual GUI review.
- Document privacy, accessibility, packaging, and known limits.
- Prepare a concise handoff that a reviewer can run.

## 🧠 Layman Explanation

Finishing the code is not the same as finishing the project. A portfolio project needs a final inspection. You ask, "Can someone else run it? Can they see what it proves? Are the limits honest? Are the tests meaningful?"

This review is like checking a tool before putting it on a workbench for someone else. It should be clean, labeled, and safe to try.

> Key mental model: a capstone is ready when another person can verify its promises without guessing.

## 🌍 Why This Matters

Reviewers do not only judge features. They judge engineering maturity. A short, accurate handoff with tests and limits often beats a flashy app with no verification story.

| Review Area | Evidence To Provide |
|---|---|
| Correctness | `--test` output and focused unit tests |
| Privacy | Fictional data only and explicit storage path |
| Accessibility | Keyboard path and status text checklist |
| Packaging | Import-safe `main()` and launch flags |
| Performance | No slow work in callbacks for current scope |
| Maintainability | Separate model, repository, presenter, and GUI code |

## 📚 Concept Walkthrough

A final review combines automated checks and manual checks.

| Check Type | What It Can Prove | What It Cannot Prove Alone |
|---|---|---|
| Unit tests | validation, summaries, repository behavior | real visual layout quality |
| Smoke command | startup and demo path | keyboard comfort |
| Manual GUI checklist | focus, labels, readability | hidden logic correctness |
| Handoff note | reviewer instructions | actual behavior without tests |

## 💻 Code Example: Review Checklist Generator

Save this as `portfolio_review.py`.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewItem:
    area: str
    question: str
    evidence: str


def desktop_capstone_review() -> list[ReviewItem]:
    return [
        ReviewItem("Correctness", "Do model and repository tests pass?", "Run --test"),
        ReviewItem("Privacy", "Is all data fictional and local?", "Read README storage note"),
        ReviewItem("Accessibility", "Can the form be used with the keyboard?", "Manual GUI checklist"),
        ReviewItem("Responsiveness", "Do callbacks avoid slow work?", "Inspect callback bodies"),
        ReviewItem("Packaging", "Is GUI launch explicit?", "Run default command and --show separately"),
        ReviewItem("Handoff", "Can a reviewer run it without guessing?", "README commands"),
    ]


def format_review(items: list[ReviewItem]) -> str:
    lines = ["Desktop capstone review:"]
    for item in items:
        lines.append(f"- {item.area}: {item.question} Evidence: {item.evidence}.")
    return "\n".join(lines)


def main() -> None:
    print(format_review(desktop_capstone_review()))


if __name__ == "__main__":
    main()
```

The checklist is deliberately concrete. It avoids vague claims like "make it better" and focuses on evidence.

## ⚠️ Common Mistakes

- Treating "the window opens" as the full test plan.
- Writing a README that shows screenshots but no commands.
- Forgetting to say where local data is stored.
- Claiming accessibility because labels exist, without keyboard review.
- Publishing a portfolio app with real names, emails, or customer notes.

## 💡 Reminder

Portfolio polish is not decoration. It is the ability to prove what the app does and explain what it does not do yet.

## 🧼 Clean-Code Lens

- Keep tests deterministic.
- Use fictional data in examples and screenshots.
- Keep manual review steps short and repeatable.
- State known limits without apologizing.
- Make the default command safe in automated environments.

## 🧪 Practice Tasks

1. Write a five-line README run section for the capstone.
2. Add one manual keyboard review step.
3. Add one privacy note for local SQLite data.
4. List two features intentionally out of scope.
5. Write one test name for repository behavior and one test name for validation behavior.

## ✅ Knowledge Check

1. Why are automated tests not enough for GUI quality?
2. Why is manual clicking not enough for core correctness?
3. What should a privacy note say for a local portfolio app?
4. Why should known limits be documented?
5. What should the default command do in a course verification environment?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  README: install/run/test/show
  MANUAL: keyboard, focus, status, close
  PRIVACY: local path, fictional data, no upload
  LIMITS: honest next steps
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: visual review, logic tests, storage disclosure, scope honesty, headless default
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: tkinter](https://docs.python.org/3.14/library/tkinter.html)
- [Python Packaging User Guide: Packaging projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Final review turns a working app into portfolio evidence.
- Automated and manual checks answer different questions.
- Privacy and accessibility claims need explicit review.
- Honest handoff notes make a beginner project look more professional.
