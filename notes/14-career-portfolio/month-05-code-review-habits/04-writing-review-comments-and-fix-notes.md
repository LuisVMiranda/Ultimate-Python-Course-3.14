# 04 - Writing Review Comments and Fix Notes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write review comments that are specific and useful.
- Distinguish blockers, suggestions, and questions.
- Keep feedback respectful without becoming vague.
- Generate simple review-comment drafts with Python.
- Avoid exposing private data in review examples.

## 🧠 Layman Explanation

A review comment is a signpost. It should point to a clear spot, explain the concern, and suggest what to do next.

"This is confusing" may be honest, but it does not help much. "This function writes the report before checking whether the path is inside the project folder; validate the path first" gives the author a place to work.

> Mental model: useful comments connect evidence, risk, and next action.

## 🌍 Why This Matters

Professional review communication affects team trust. Beginners who can ask clear questions, explain risks, and accept feedback calmly are easier to mentor and easier to hire.

| Comment Type | Purpose | Example |
|---|---|---|
| Blocker | Must fix before publishing | "This sample includes a real token-like value." |
| Suggestion | Improvement but not a stop sign | "Consider naming this `report_path`." |
| Question | Clarify intent | "Should empty entries be rejected?" |
| Praise with evidence | Reinforce a good habit | "The test name clearly describes the edge case." |

## 📚 Concept Walkthrough

| Comment Part | Question It Answers | Example |
|---|---|---|
| Location | Where is the concern? | `review.py`, validation function |
| Evidence | What did you observe? | Empty title is accepted |
| Risk | Why does it matter? | Report could look complete when it is not |
| Action | What should happen next? | Reject empty titles before writing output |

Respectful does not mean softening every point until it disappears. It means being precise, fair, and focused on the work.

## 💻 Code Example

This example formats review comments from structured notes.

```python
from dataclasses import dataclass


VALID_TYPES = {"blocker", "suggestion", "question", "praise"}


@dataclass(frozen=True)
class ReviewComment:
    comment_type: str
    location: str
    evidence: str
    risk_or_reason: str
    next_action: str


def format_comment(comment: ReviewComment) -> str:
    if comment.comment_type not in VALID_TYPES:
        raise ValueError(f"Unsupported comment type: {comment.comment_type}")
    return (
        f"[{comment.comment_type.upper()}] {comment.location}\n"
        f"Evidence: {comment.evidence}\n"
        f"Why it matters: {comment.risk_or_reason}\n"
        f"Next action: {comment.next_action}"
    )


comment = ReviewComment(
    comment_type="blocker",
    location="sample-data.json",
    evidence="The example contains a real-looking email address.",
    risk_or_reason="Public portfolio samples should use fictional personal data.",
    next_action="Replace it with a clearly fictional address before publishing.",
)

print(format_comment(comment))
```

The format keeps the comment direct without attacking the author.

## ⚠️ Common Mistakes

- Writing comments that only express frustration.
- Asking a question when the issue is actually a blocker.
- Giving a blocker without evidence.
- Including secrets or private names in review examples.
- Writing so many comments that the most important one gets lost.

## 💡 Reminder

Strong review comments are kind because they are clear.

## 🧼 Clean-Code Lens

- Validate comment types.
- Keep formatting separate from comment data.
- Use exact locations when possible.
- Prefer one clear action over several vague options.
- Avoid private examples in generated review notes.

## 🧪 Practice Tasks

1. Add a `severity` field to the dataclass.
2. Add a function that blocks comments containing `password` or `token`.
3. Write one suggestion comment for unclear naming.
4. Write one question comment about an edge case.
5. Rewrite a vague comment into evidence-risk-action format.

## ✅ Knowledge Check

1. What are the four parts of a useful review comment?
2. Why should a blocker include evidence?
3. Why is a question different from a blocker?
4. Why avoid private data in review examples?
5. What makes a respectful comment still direct?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: location, evidence, risk, next action
END

QUESTION 2
BEGIN
  CONSIDER: credibility, actionability, fair review
END

QUESTION 3
BEGIN
  CONSIDER: uncertainty, must-fix, reviewer intent
END

QUESTION 4
BEGIN
  CONSIDER: public history, secrets, personal data, trust
END

QUESTION 5
BEGIN
  CONSIDER: focused on work, specific language, no personal attack
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [GitHub Docs: Reviewing proposed changes in a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)

## 🧭 Takeaways

- Useful comments point to evidence and action.
- Clear blockers protect readers and projects.
- Respectful review language is specific, not vague.

