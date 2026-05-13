# 01 - README Purpose, Audience, and Project Promise

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a project README is for.
- Identify the main audience for a beginner Python project.
- Write a project promise that is useful, honest, and specific.
- Avoid vague or inflated README openings.
- Use Python to review a short README introduction for missing context.

## 🧠 Layman Explanation

A README is the front door of a project. Before someone reads your code, runs your tests, or asks you questions, the README should tell them where they are and why the project exists.

For a learner, the README is also portfolio evidence. It shows whether you can explain your work clearly. A project with simple code and a clear README often feels more professional than a larger project that leaves the reader guessing.

> Mental model: a README should help a stranger decide whether to keep reading, run the project, or leave it alone.

## 🌍 Why This Matters

Hiring reviewers, classmates, mentors, maintainers, and future teammates all read projects with limited time. They need fast answers:

| Reader Question | README Responsibility | Weak README Symptom |
|---|---|---|
| What is this? | Name the project and purpose. | Starts with a file list only. |
| Who is it for? | Identify the intended user or scenario. | Says "for everyone." |
| Why is it useful? | Explain the real problem. | Lists technologies without value. |
| Can I try it? | Point to setup and usage. | Assumes the author's machine. |
| Should I trust it? | State evidence and limitations. | Claims production readiness too early. |

Career work depends on this clarity. A README is not a sales page, but it should make the project easy to understand.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Professional Use |
|---|---|---|
| Audience | The person reading the README | Shapes vocabulary, examples, and setup detail |
| Project promise | The useful thing the project claims to do | Keeps the README focused |
| Scope | What the project includes and excludes | Prevents misleading claims |
| Evidence | What proves the project was checked | Builds trust |

The first paragraph should usually answer: "This project helps [audience] do [task] by [approach]." For a learner project, keep the promise small and concrete.

## 💻 Code Example

This small reviewer checks whether a README opening mentions a project name, an audience, and a purpose. It does not judge writing quality perfectly; it catches obvious missing context.

```python
from dataclasses import dataclass


AUDIENCE_WORDS = ("learner", "developer", "student", "team", "user", "maintainer")
PURPOSE_WORDS = ("helps", "tracks", "organizes", "generates", "checks", "summarizes")


@dataclass(frozen=True)
class ReadmeOpeningReview:
    project_name: str
    problems: tuple[str, ...]

    @property
    def ready_for_revision(self) -> bool:
        return not self.problems


def review_opening(project_name: str, opening: str) -> ReadmeOpeningReview:
    lowered = opening.lower()
    problems: list[str] = []
    if project_name.lower() not in lowered:
        problems.append("opening does not name the project")
    if not any(word in lowered for word in AUDIENCE_WORDS):
        problems.append("opening does not identify an audience")
    if not any(word in lowered for word in PURPOSE_WORDS):
        problems.append("opening does not explain a useful purpose")
    if "production ready" in lowered or "expert" in lowered:
        problems.append("opening uses an inflated claim")
    return ReadmeOpeningReview(project_name=project_name, problems=tuple(problems))


opening = (
    "Study Ledger helps Python learners track practice sessions, evidence, "
    "and next actions in a small local JSON file."
)
review = review_opening("Study Ledger", opening)
print(review.ready_for_revision)
print(review.problems)
```

The reviewer is intentionally simple. It supports the writing process; it does not replace human judgment.

## ⚠️ Common Mistakes

- Opening with "This is my project" instead of the project purpose.
- Listing tools before explaining the problem.
- Claiming the project is production ready without tests, deployment evidence, or user feedback.
- Writing for yourself instead of a stranger.
- Hiding beginner status instead of explaining the project honestly.

## 💡 Reminder

Start a README with a useful promise, not a technology inventory.

## 🧼 Clean-Code Lens

- Keep review rules small and easy to explain.
- Store keyword lists as constants so they are easy to adjust.
- Return structured review data instead of printing inside the review function.
- Treat automated review as a checklist helper, not a truth machine.

## 🧪 Practice Tasks

1. Write a one-paragraph README opening for a fictional task tracker.
2. Rewrite the paragraph for a different audience, such as a mentor or teammate.
3. Add a blocked phrase such as "guaranteed" to the reviewer.
4. Explain one thing this reviewer cannot detect.

## ✅ Knowledge Check

1. What is the main job of a README opening?
2. Why should a beginner project avoid inflated claims?
3. What is the difference between audience and project promise?
4. Why does the code return a review object instead of printing every problem directly?
5. What should a human still review after this script passes?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: stranger, purpose, keep reading
END

QUESTION 2
BEGIN
  CONSIDER: trust, evidence, honest portfolio
END

QUESTION 3
BEGIN
  CONSIDER: reader, useful task, scope
END

QUESTION 4
BEGIN
  CONSIDER: testability, reusable data, separation of concerns
END

QUESTION 5
BEGIN
  CONSIDER: clarity, accuracy, tone, missing context
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
- [GitHub Docs: Writing on GitHub](https://docs.github.com/en/get-started/writing-on-github)

## 🧭 Takeaways

- A README is the project's front door.
- A good opening names the project, audience, and useful purpose.
- Honest scope is stronger than exaggerated marketing.
- Python can help catch missing pieces, but writing still needs judgment.

