# 03 - Readable Commit Messages and Change Notes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write commit messages that explain intent.
- Connect commits to learning-log change notes.
- Avoid inflated or vague portfolio language.
- Use Python to review simple message quality rules.
- Explain how change notes help future reviewers.

## 🧠 Layman Explanation

A commit message is a label on a saved project snapshot. A poor label says "stuff." A useful label says what changed and why it matters.

A change note is slightly broader. It tells a reader what the learner did, what evidence exists, and what still needs work. Commit messages help inside the project history. Change notes help people reading the portfolio from the outside.

> Mental model: a commit message names the snapshot; a change note explains the progress.

## 🌍 Why This Matters

Junior candidates often lose credibility by presenting work with unclear history. Reviewers do not expect perfection from beginners, but they do expect honesty and basic communication.

Readable commit messages and change notes help a reviewer answer:

- What changed?
- Why was it changed?
- How can I inspect it?
- What is still unfinished?

Those questions appear in real code review, freelancing handoffs, support tickets, and team retrospectives.

## 📚 Concept Walkthrough

| Writing Surface | Main Audience | Good Example | Weak Example |
|---|---|---|---|
| Commit subject | Future code reviewer | `Add JSON validation for learning entries` | `update` |
| Commit body | Teammate needing context | `Reject private markers before log export.` | `more changes` |
| Learning-log note | Portfolio reader | `Built a validator and tested missing topic cases.` | `Did Git today` |
| README milestone | Recruiter or mentor | `Month 01: local learning log with privacy checks` | `Python project` |

## 💻 Commit Message Pattern

Use a short subject line that starts with a verb:

```text
Add learning-entry validation
Document Git review checklist
Reject private markers in public log export
Refactor log formatting into small functions
```

Avoid pretending every commit is a finished product. "Add", "Document", "Reject", "Refactor", "Test", and "Clarify" are usually more honest than "Complete" or "Perfect."

## 💻 Code Example

This script reviews simple commit-message habits. It does not enforce a universal team standard. It gives beginners fast feedback before they build bad habits.

```python
APPROVED_VERBS = {"add", "clarify", "document", "fix", "refactor", "reject", "test", "update"}
VAGUE_WORDS = {"stuff", "things", "misc", "changes", "final", "perfect"}


def review_commit_subject(subject: str) -> list[str]:
    cleaned = " ".join(subject.strip().split())
    issues: list[str] = []

    if not cleaned:
        issues.append("subject is empty")
        return issues
    if len(cleaned) > 72:
        issues.append("subject is longer than 72 characters")
    first_word = cleaned.split()[0].lower()
    if first_word not in APPROVED_VERBS:
        issues.append("subject should start with a clear action verb")
    lowered = cleaned.lower()
    if any(word in lowered for word in VAGUE_WORDS):
        issues.append("subject uses vague or inflated wording")
    return issues


subjects = [
    "Add learning-entry validation",
    "update stuff",
    "Perfect final portfolio version with everything completed forever",
]

for subject in subjects:
    problems = review_commit_subject(subject)
    print(subject, "OK" if not problems else problems)
```

The goal is judgment, not bureaucracy. A message can pass these checks and still be weak if it does not match the actual diff.

## ⚠️ Common Mistakes

- Writing messages after forgetting what changed.
- Using "final" too early.
- Making a message sound bigger than the diff.
- Hiding uncertainty instead of documenting a next check.
- Copying corporate commit rules without understanding the review problem.

## 💡 Reminder

Good commit writing is honest, specific, and proportional to the change.

## 🧼 Clean-Code Lens

- Keep message review logic small and explainable.
- Treat wording checks as feedback, not as a replacement for reading the diff.
- Avoid hard-coding private project names into reusable scripts.
- Keep learning-log summaries factual.
- Prefer "next action" over vague self-judgment.

## 🧪 Practice Tasks

1. Rewrite `update` into three better commit messages for three different changes.
2. Write a change note for a Python file you edited recently.
3. Review five past commit messages and mark which are inspectable.
4. Add one new vague word to the code example and explain why it is risky.

## ✅ Knowledge Check

1. What should a commit subject communicate?
2. How is a learning-log change note different from a commit message?
3. Why is "final" often a risky word in beginner projects?
4. Why should a message match the actual diff?
5. What is the limitation of automated message checks?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: action, scope, intent
END

QUESTION 2
BEGIN
  CONSIDER: project history, external reader, learning context
END

QUESTION 3
BEGIN
  CONSIDER: unfinished work, inflated claim, future changes
END

QUESTION 4
BEGIN
  CONSIDER: trust, reviewability, accurate history
END

QUESTION 5
BEGIN
  CONSIDER: heuristics, human judgment, diff review
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: list](https://docs.python.org/3.14/tutorial/datastructures.html#more-on-lists)
- [Official Python 3.14 documentation: set types](https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset)
- [Git documentation: git-commit](https://git-scm.com/docs/git-commit)
- [Git Book: Viewing the Commit History](https://git-scm.com/book/en/v2/Git-Basics-Viewing-the-Commit-History)

## 🧭 Takeaways

- Commit messages are part of portfolio evidence.
- A good message is specific without exaggerating.
- Change notes translate project work into learning progress.
- Automated checks can teach habits, but they cannot replace judgment.
