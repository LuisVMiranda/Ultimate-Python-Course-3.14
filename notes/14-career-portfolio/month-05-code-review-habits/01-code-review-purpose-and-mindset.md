# 01 - Code Review Purpose and Mindset

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain code review in plain language.
- Separate review of the work from judgment of the person.
- Identify the main goals of a self-review.
- Use a small Python structure to record review notes.
- Explain why portfolio code needs honest review before public sharing.

## 🧠 Layman Explanation

Code review is like proofreading a resume before sending it. You are not asking, "Am I a good person?" You are asking, "Will this create confusion, break for someone else, leak private information, or fail to show my best work?"

A self-review is the first pass. Before another person sees the project, you slow down and inspect the changes like a future teammate would.

> Mental model: review is a quality conversation with evidence, not a personality test.

## 🌍 Why This Matters

Junior developers are often judged by how they respond to feedback, how carefully they prepare work, and whether their projects are safe to inspect. A small portfolio project with thoughtful review notes can look more professional than a larger project with vague claims and hidden mistakes.

| Review Goal | Beginner Question | Professional Habit |
|---|---|---|
| Correctness | Does it work? | Check behavior and edge cases. |
| Clarity | Can I explain it? | Name code and notes clearly. |
| Safety | Did I expose anything private? | Scan for secrets and private data. |
| Tests | Can I prove the change? | Add focused evidence. |
| Scope | Did I change too much? | Keep changes reviewable. |

## 📚 Concept Walkthrough

| Term | Meaning | Portfolio Use |
|---|---|---|
| Review note | A short observation about a change | Record what needs checking |
| Finding | A specific issue or risk | Fix before publishing |
| Evidence | A test, output, screenshot, or explanation | Show why a claim is believable |
| Blocker | A problem that should stop publication | Secret, broken test, misleading claim |

Review notes should be concrete. "Bad code" is not useful. "The function writes files before validating the output path" is useful.

## 💻 Code Example

This example records a few self-review notes for a fictional portfolio utility.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewNote:
    area: str
    evidence: str
    action: str
    blocks_publication: bool


def summarize_notes(notes: tuple[ReviewNote, ...]) -> dict[str, int]:
    blockers = sum(1 for note in notes if note.blocks_publication)
    ready_notes = len(notes) - blockers
    return {"total": len(notes), "blockers": blockers, "ready_notes": ready_notes}


notes = (
    ReviewNote(
        area="tests",
        evidence="Validation tests pass for missing topic and negative minutes.",
        action="Keep tests in the README evidence section.",
        blocks_publication=False,
    ),
    ReviewNote(
        area="privacy",
        evidence="Example data still contains a real email address.",
        action="Replace with fictional sample data before publishing.",
        blocks_publication=True,
    ),
)

print(summarize_notes(notes))
```

The important habit is not the dataclass itself. The habit is naming the evidence, action, and publication boundary.

## ⚠️ Common Mistakes

- Treating review feedback as an insult.
- Writing vague notes like "clean up later."
- Reviewing only formatting and ignoring behavior.
- Publishing portfolio examples with private data.
- Saying "approved" when no human reviewer has approved the work.

## 💡 Reminder

A self-review should make the next human review easier, not pretend the project is finished.

## 🧼 Clean-Code Lens

- Store review notes with named fields instead of loose strings.
- Keep action language specific.
- Mark blockers honestly.
- Separate evidence from opinion.
- Avoid claims that sound like final approval.

## 🧪 Practice Tasks

1. Add a `severity` field with values like `info`, `warning`, and `blocker`.
2. Add one note about documentation evidence.
3. Add one note about a possible edge case.
4. Write a two-sentence explanation of why review is not personal criticism.
5. Change the summary so it counts notes by area.

## ✅ Knowledge Check

1. What is the main purpose of a self-review?
2. Why is "bad code" a weak review note?
3. Why should privacy issues block publication?
4. What is the difference between evidence and opinion?
5. What does a self-review not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: prepare work, catch risks, make human feedback easier
END

QUESTION 2
BEGIN
  CONSIDER: vague, no location, no action, no evidence
END

QUESTION 3
BEGIN
  CONSIDER: public portfolio, private data, secrets, trust
END

QUESTION 4
BEGIN
  CONSIDER: observable fact, judgment, test output, specific example
END

QUESTION 5
BEGIN
  CONSIDER: approval, job readiness, production readiness, final quality
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [GitHub Docs: Reviewing proposed changes in a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)

## 🧭 Takeaways

- Review is a professional habit, not a personal attack.
- Useful review notes combine area, evidence, action, and boundary.
- Portfolio work should be self-reviewed before it becomes public evidence.

