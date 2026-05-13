# 01 - Technical Storytelling Purpose, Audience, and Proof

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what technical storytelling means in a career portfolio.
- Identify the reader, promise, and proof behind a project story.
- Separate evidence from unsupported claims.
- Use Python to review whether a story brief has enough substance.
- Keep public story drafts honest and privacy-safe.

## 🧠 Layman Explanation

Technical storytelling is not making a project sound bigger than it is. It is explaining what problem you worked on, why your choices made sense, what proof you have, and what you would improve next.

Think of it like showing your work on a math problem. The final answer matters, but a reviewer also wants to see your reasoning, your checks, and your awareness of limits.

> Mental model: a good project story says, "Here is the problem, here is what I tried, here is the evidence, and here is what I still know is unfinished."

## 🌍 Why This Matters

Junior candidates often list projects without explaining them. A recruiter, mentor, or engineering reviewer may not have time to run every project, so the written story becomes the first signal of judgment.

Technical storytelling helps reviewers answer useful questions:

- Did the learner understand the problem?
- Did they make choices for a reason?
- Did they test or validate anything?
- Did they avoid exposing private data?
- Can they talk about limitations without hiding them?

This lesson applies the Career and Portfolio Agent, Cybersecurity Agent, Testing and Quality Agent, and Proofreading and Learning Experience Agent. The examples use fictional project data only.

## 📚 Concept Walkthrough

| Story Part | Plain Meaning | Review Value |
|---|---|---|
| Audience | Who should read it | Keeps the story focused |
| Promise | What the story will prove | Prevents vague summaries |
| Proof | Evidence the reader can inspect | Makes claims credible |
| Boundary | What the story does not prove | Prevents inflated claims |
| Privacy check | What must stay out | Protects secrets and personal data |

## 💻 Code Example

This small reviewer checks whether a fictional story brief has a clear audience, a realistic promise, inspectable proof, and no blocked public markers.

```python
from dataclasses import dataclass


BLOCKED_MARKERS = ("password", "api key", "real customer", "home address", "guaranteed hire")
PROOF_WORDS = ("test", "readme", "report", "screenshot", "demo", "case study")


@dataclass(frozen=True)
class StoryBrief:
    project_title: str
    audience: str
    promise: str
    proof_points: tuple[str, ...]
    boundary: str


def combined_text(brief: StoryBrief) -> str:
    values = [brief.project_title, brief.audience, brief.promise, brief.boundary, *brief.proof_points]
    return " ".join(values).lower()


def review_story_brief(brief: StoryBrief) -> list[str]:
    findings: list[str] = []
    text = combined_text(brief)

    if len(brief.audience.split()) < 5:
        findings.append("audience needs a specific reader")
    if len(brief.promise.split()) < 8:
        findings.append("promise needs a concrete learning or project claim")
    if len(brief.proof_points) < 2:
        findings.append("include at least two proof points")
    if not any(word in text for word in PROOF_WORDS):
        findings.append("proof should mention tests, README, report, screenshot, demo, or case study")
    if not brief.boundary.strip():
        findings.append("include one honest boundary")

    for marker in BLOCKED_MARKERS:
        if marker in text:
            findings.append(f"blocked public marker found: {marker}")

    return findings


brief = StoryBrief(
    project_title="Learning Log Validator",
    audience="A mentor reviewing early Python portfolio evidence",
    promise="Shows that I can validate local learning records and explain privacy boundaries.",
    proof_points=("unittest checks for missing topics", "README setup notes", "JSON report example"),
    boundary="Local practice data only; no account synchronization or production deployment.",
)

findings = review_story_brief(brief)
print("ready for draft:", not findings)
print("findings:", findings)
```

The code does not publish anything. It reviews text before the learner turns it into a public story.

## ⚠️ Common Mistakes

- Writing a dramatic story without evidence.
- Saying a project is production-ready because it worked once locally.
- Forgetting who the reader is.
- Including real names, customer details, tokens, private file paths, or screenshots with personal data.
- Treating the story as a replacement for working code.

## 💡 Reminder

A technical story is not decoration. It is a reviewed explanation of evidence.

## 🧼 Clean-Code Lens

- Keep the story data separate from the review rules.
- Use explicit blocked markers for privacy and inflated claims.
- Return findings instead of printing inside the review function.
- Keep the function deterministic so it can be tested.
- Prefer simple checks before complex scoring.

## 🧪 Practice Tasks

1. Add a `reviewer_goal` field to the `StoryBrief`.
2. Add a warning when every proof point is shorter than four words.
3. Write one story promise for a calculator project without using inflated language.
4. Replace one vague proof point with a specific test, README, report, or demo artifact.
5. Explain what the story does not prove.

## ✅ Knowledge Check

1. What is the difference between a technical story and a project advertisement?
2. Why does the story need a specific audience?
3. Why are proof points stronger than broad claims?
4. What privacy risks should be checked before sharing a story?
5. Why should a case study include a boundary?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: reasoning, evidence, limits, not hype
END

QUESTION 2
BEGIN
  CONSIDER: reader, focus, relevant proof, useful detail
END

QUESTION 3
BEGIN
  CONSIDER: inspectable artifact, tests, README, report, demo
END

QUESTION 4
BEGIN
  CONSIDER: secrets, private data, real customer, personal path, screenshots
END

QUESTION 5
BEGIN
  CONSIDER: honest scope, no guarantee, learning stage, next review
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [GitHub Docs: Writing on GitHub](https://docs.github.com/en/get-started/writing-on-github)
- [GitHub Docs: Best practices for GitHub Docs](https://docs.github.com/en/contributing/writing-for-github-docs/best-practices-for-github-docs)

## 🧭 Takeaways

- Technical storytelling explains reasoning, proof, and limits.
- The audience decides which details matter.
- Public portfolio stories must be privacy-safe and claim-safe.
- A simple Python reviewer can catch vague, unsafe, or inflated drafts early.

