# 01 - Portfolio Homepage Purpose and Audience

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a beginner portfolio homepage is for.
- Identify the likely audience for a junior Python portfolio.
- Separate evidence from claims.
- Draft a small portfolio profile with honest positioning.
- Use Python to check whether a homepage summary is specific enough.

## 🧠 Layman Explanation

A portfolio homepage is like the front desk of a small workshop. It should quickly answer three questions: who is this learner, what can they show, and what should I inspect next?

It is not a trophy wall where every sentence says "expert." A strong beginner portfolio is honest, organized, and easy to inspect.

> Mental model: a portfolio homepage points to evidence; it does not replace the evidence.

## 🌍 Why This Matters

Hiring managers, mentors, clients, and classmates may spend only a short time deciding whether to inspect a project. A homepage helps them scan your work without searching through scattered folders.

| Audience | What They Need | Weak Homepage Habit |
|---|---|---|
| Mentor | What feedback you want | Vague "please review everything" text |
| Recruiter | What projects demonstrate | Inflated job-ready claims |
| Classmate | How to learn from your work | Missing setup and context |
| Future you | What changed over time | No dates, scope, or limitations |

## 📚 Concept Walkthrough

| Term | Meaning | Portfolio Use |
|---|---|---|
| Audience | The person reading the homepage | Guides wording and detail |
| Positioning | How you describe your current skill level | Keeps claims honest |
| Evidence | A project, test result, README, or explanation | Supports what you say |
| Next action | What the reader should inspect next | Prevents a dead end |

Good homepage copy is specific. "I am learning Python through local automation, data validation, and small command-line projects" is stronger than "I am passionate about technology."

## 💻 Code Example

This example checks whether a profile summary has enough concrete signals for a draft homepage.

```python
from dataclasses import dataclass


REQUIRED_SIGNALS = ("python", "project", "learning")
BLOCKED_CLAIMS = ("expert", "guaranteed", "production ready", "hire me now")


@dataclass(frozen=True)
class PortfolioProfile:
    name: str
    headline: str
    summary: str
    audience: str


def review_profile(profile: PortfolioProfile) -> list[str]:
    findings: list[str] = []
    combined = f"{profile.headline} {profile.summary}".lower()

    if len(profile.name.split()) < 2:
        findings.append("Use a readable display name or portfolio label.")
    if len(profile.headline.split()) < 5:
        findings.append("Headline should explain the current learning focus.")
    for signal in REQUIRED_SIGNALS:
        if signal not in combined:
            findings.append(f"Add a concrete signal: {signal}.")
    for claim in BLOCKED_CLAIMS:
        if claim in combined:
            findings.append(f"Remove inflated claim: {claim}.")
    if "mentor" not in profile.audience.lower() and "recruiter" not in profile.audience.lower():
        findings.append("Name a realistic audience, such as mentor or recruiter.")

    return findings


profile = PortfolioProfile(
    name="Alex Rivera",
    headline="Python learner building small project evidence",
    summary="I am learning Python with local projects, clear READMEs, tests, and honest limitations.",
    audience="Mentors and junior-role recruiters",
)

print(review_profile(profile) or ["Profile draft is specific enough for review."])
```

The checker is intentionally modest. It does not decide whether the learner is employable. It checks whether the homepage draft gives the reader enough context to continue.

## ⚠️ Common Mistakes

- Writing a homepage for everyone instead of a specific reader.
- Making claims that the projects do not prove.
- Hiding project limitations.
- Using vague phrases without evidence.
- Treating the homepage as a replacement for project READMEs and tests.

## 💡 Reminder

Your homepage should make the next inspection easier: project, evidence, limitation, and next step.

## 🧼 Clean-Code Lens

- Store profile data in named fields.
- Keep validation rules separate from display text.
- Use explicit blocked-claim lists.
- Return findings instead of printing inside the review function.
- Make the checker conservative and easy to change.

## 🧪 Practice Tasks

1. Add a `focus_areas` tuple to the profile.
2. Require at least two focus areas.
3. Add a finding when the summary has fewer than twelve words.
4. Write a homepage summary for a fictional learner.
5. Explain why "production ready" is too strong for a beginner project homepage.

## ✅ Knowledge Check

1. What is the main purpose of a portfolio homepage?
2. Why should a beginner homepage avoid inflated claims?
3. What is the difference between audience and evidence?
4. Why does the code return findings instead of printing inside `review_profile()`?
5. What should the homepage invite the reader to do next?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: front door, evidence, next inspection, clarity
END

QUESTION 2
BEGIN
  CONSIDER: trust, project evidence, honest level, public profile
END

QUESTION 3
BEGIN
  CONSIDER: reader, proof, project, test, README
END

QUESTION 4
BEGIN
  CONSIDER: testable function, reusable result, separate display
END

QUESTION 5
BEGIN
  CONSIDER: inspect project, read README, review evidence, give feedback
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- A homepage is an index to evidence.
- Honest positioning is more professional than exaggerated confidence.
- Specific audience, project focus, and next action make a portfolio easier to review.

