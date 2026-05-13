# Capstone Scope and Architecture

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose a backend capstone that is realistic, useful, and small enough to finish well.
- Write a project brief that names users, workflows, data, risks, and quality goals.
- Design a module layout that separates HTTP, services, storage, configuration, and tests.
- Explain why a portfolio project needs honest constraints instead of inflated claims.

## 🧠 Layman Explanation

A capstone is like building a small professional workshop. You do not need a giant factory. You need clear benches, labeled tools, safety rules, and proof that the workbench can produce something useful.

> Key mental model: a strong capstone is narrow enough to finish carefully and realistic enough to prove professional judgment.

The mistake many beginners make is choosing a huge idea and finishing only the visible surface. A backend portfolio project is stronger when it solves one clear workflow with clean boundaries, tests, and honest documentation.

## 🌍 Why This Matters

Hiring teams usually cannot trust a project just because it has routes and screenshots. They look for signals that you understand how backend software survives real use: messy input, private data, persistence, failure, logs, tests, and maintainable structure.

A good Month 12 capstone can become a portfolio anchor. It should say, "I can design a small backend system, explain tradeoffs, and verify behavior."

## 📚 Concept Walkthrough

| Architecture Piece | Plain Meaning | Professional Use |
|---|---|---|
| Project brief | The promise of what the app does and does not do | Prevents scope creep |
| Domain model | The important nouns and rules | Keeps logic from becoming route spaghetti |
| Service layer | Small functions for workflows | Makes behavior testable without an HTTP server |
| Repository layer | Data access boundary | Keeps SQL and storage decisions contained |
| Interface layer | HTTP request and response code | Converts web input into safe service calls |
| Quality evidence | Tests, logs, review notes, and release checklist | Makes portfolio claims credible |

Choose a project with one main workflow:

| Capstone Idea | Main Workflow | Useful Professional Signal |
|---|---|---|
| Job tracker API | Track applications, interviews, and follow-ups | CRUD, dates, privacy, search |
| Issue tracker | Create, assign, update, and close tickets | Status rules, filtering, ownership |
| Client intake system | Collect requests and triage them | Validation, privacy, audit notes |
| Knowledge base API | Publish internal notes with tags | Search, permissions, content safety |

## 💻 Code Example

This example creates a short capstone brief from structured data. The same shape can become the first section of a README.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class CapstoneBrief:
    name: str
    user: str
    workflow: str
    private_data: tuple[str, ...]
    quality_goals: tuple[str, ...]
    out_of_scope: tuple[str, ...]


def format_brief(brief: CapstoneBrief) -> str:
    private_items = ", ".join(brief.private_data)
    goals = "\n".join(f"- {goal}" for goal in brief.quality_goals)
    limits = "\n".join(f"- {item}" for item in brief.out_of_scope)
    return (
        f"# {brief.name}\n\n"
        f"User: {brief.user}\n\n"
        f"Core workflow: {brief.workflow}\n\n"
        f"Private data handled: {private_items}\n\n"
        f"Quality goals:\n{goals}\n\n"
        f"Out of scope for this learning build:\n{limits}\n"
    )


def example_brief() -> CapstoneBrief:
    return CapstoneBrief(
        name="Interview Pipeline Tracker",
        user="A job seeker tracking applications and interview steps.",
        workflow="Create applications, record follow-up dates, and review next actions.",
        private_data=("company names", "contacts", "notes", "interview dates"),
        quality_goals=(
            "Validate user input before storage.",
            "Keep HTTP handlers thin and service logic testable.",
            "Log operational events without exposing private notes.",
            "Include regression tests for validation and ownership checks.",
        ),
        out_of_scope=(
            "Real email delivery",
            "Public multi-tenant deployment",
            "Third-party OAuth",
        ),
    )


if __name__ == "__main__":
    print(format_brief(example_brief()))
```

The brief is not busywork. It protects the learner from building random features that do not support the portfolio story.

## ⚠️ Common Mistakes

- Choosing a capstone that requires too many external services.
- Hiding all logic inside route functions.
- Building screenshots before the data and error behavior are reliable.
- Forgetting privacy because the project is "just a demo."
- Claiming production readiness without production infrastructure.
- Skipping tests because the app can be clicked manually.

## 💡 Reminder

Scope is an engineering decision. A smaller project with strong evidence beats a larger project with weak behavior.

## 🧼 Clean-Code Lens

- Name modules after responsibilities, not vague layers.
- Keep route handlers short enough to read in one screen.
- Put validation close to the input boundary.
- Put business rules in service functions that tests can call directly.
- Keep database access behind repository functions.
- Document out-of-scope production needs honestly.

## 🧪 Practice Tasks

1. Pick one capstone idea from the table or write your own.
2. Write a `CapstoneBrief` for the project.
3. List three pieces of private or sensitive data the app may handle.
4. Draft a module layout with `app/http.py`, `app/services.py`, `app/repositories.py`, `app/config.py`, and `tests/`.
5. Write three quality goals that can be proven with tests or review evidence.

## ✅ Knowledge Check

1. Why is a narrow capstone often stronger than a large unfinished app?
2. What is the difference between an HTTP handler and a service function?
3. Why should private data be listed in the project brief?
4. What makes a portfolio claim credible?
5. Which production concerns should not be faked in a learning project?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: focused scope, complete evidence, maintainability
  CONSIDER: web boundary versus reusable workflow logic
  CONSIDER: validation, logs, storage, privacy, authorization
  CONSIDER: tests, architecture notes, release checklist, honest caveats
  WATCH: HTTPS, managed secrets, monitoring, backups, production server
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Secure Coding Practices Quick Reference Guide](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/)

## 🧭 Takeaways

- A capstone should prove judgment, not just feature count.
- Architecture starts with boundaries a beginner can explain.
- Honest limits make a portfolio project more trustworthy.
