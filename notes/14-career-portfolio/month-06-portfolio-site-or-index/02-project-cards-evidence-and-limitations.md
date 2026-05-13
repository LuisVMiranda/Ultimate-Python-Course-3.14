# 02 - Project Cards, Evidence, and Limitations

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write a project card that explains purpose, evidence, and limits.
- Choose proof points that a reviewer can inspect.
- Avoid vague feature lists.
- Validate project-card data before showing it publicly.
- Explain why limitations strengthen portfolio trust.

## 🧠 Layman Explanation

A project card is a label on a museum exhibit. It tells the visitor what they are looking at, why it matters, and what details deserve attention.

If the card only says "cool Python app," the reader learns almost nothing. If it names the problem, proof, limits, and next improvement, the project becomes easier to judge.

> Mental model: a project card is a promise to show inspectable evidence, not a sales pitch.

## 🌍 Why This Matters

Beginner portfolios often fail because the project list looks like decoration. Professional readers need to know what was built, what skills it demonstrates, and what remains unfinished.

| Project Card Part | Good Signal | Risky Signal |
|---|---|---|
| Problem | "Tracks study sessions locally" | "Changes education forever" |
| Evidence | "Includes five validation tests" | "Works perfectly" |
| Limitation | "No account system yet" | Hidden tradeoffs |
| Link | README or local demo path | Broken or private URL |

## 📚 Concept Walkthrough

| Term | Meaning | Portfolio Use |
|---|---|---|
| Proof point | Inspectable evidence for a claim | Test name, README section, screenshot note |
| Limitation | Honest boundary of the project | Shows judgment and scope control |
| Featured project | Work worth putting near the top | Helps readers prioritize |
| Status | Current state of the project | Draft, learning, reviewed, archived |

Limitations are not apologies. They are part of honest engineering communication.

## 💻 Code Example

This example reviews fictional project cards for evidence and limitation quality.

```python
from dataclasses import dataclass


VALID_STATUSES = {"draft", "learning", "ready for feedback"}


@dataclass(frozen=True)
class ProjectCard:
    title: str
    problem: str
    evidence: tuple[str, ...]
    limitations: tuple[str, ...]
    status: str


def review_project_card(card: ProjectCard) -> list[str]:
    findings: list[str] = []
    if len(card.title.split()) < 2:
        findings.append("Project title should be descriptive.")
    if len(card.problem.split()) < 8:
        findings.append(f"{card.title}: problem statement is too vague.")
    if len(card.evidence) < 2:
        findings.append(f"{card.title}: include at least two proof points.")
    if not card.limitations:
        findings.append(f"{card.title}: include at least one honest limitation.")
    if card.status not in VALID_STATUSES:
        findings.append(f"{card.title}: use a realistic beginner status.")
    return findings


cards = (
    ProjectCard(
        title="Learning Log Validator",
        problem="Helps a learner check local study entries before saving a JSON report.",
        evidence=("README setup section", "unittest checks for empty topic and negative minutes"),
        limitations=("Local file output only; no account system.",),
        status="ready for feedback",
    ),
    ProjectCard(
        title="Dashboard",
        problem="Shows stuff.",
        evidence=("screenshot",),
        limitations=(),
        status="perfect",
    ),
)

for project in cards:
    print(project.title, review_project_card(project))
```

The weak card fails because it is not specific. It might represent useful work, but the reader cannot tell yet.

## ⚠️ Common Mistakes

- Listing technologies without explaining the user problem.
- Saying "finished" when the project has no review evidence.
- Hiding limitations because they feel embarrassing.
- Linking to private files, local machine paths, or unavailable demos.
- Using screenshots as the only proof.

## 💡 Reminder

A useful project card answers: what problem, what proof, what limit, and what next inspection?

## 🧼 Clean-Code Lens

- Model cards with structured fields.
- Validate status values against a small approved set.
- Require evidence and limitations separately.
- Keep review functions deterministic.
- Prefer tuples for fixed sample data.

## 🧪 Practice Tasks

1. Add a `next_step` field to each card.
2. Require one evidence item to mention either `README`, `test`, or `report`.
3. Add a finding when a title contains only one generic word.
4. Write a project card for a fictional CLI utility.
5. Explain why a limitation can improve reviewer trust.

## ✅ Knowledge Check

1. What should a project card prove?
2. Why is a technology list not enough?
3. Why should a project card include limitations?
4. What does the weak `Dashboard` card fail to explain?
5. Why should statuses be constrained?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: problem, evidence, limitation, next inspection
END

QUESTION 2
BEGIN
  CONSIDER: tools, outcome, user problem, inspectable proof
END

QUESTION 3
BEGIN
  CONSIDER: honesty, scope, trust, future work
END

QUESTION 4
BEGIN
  CONSIDER: vague problem, weak evidence, no limits, inflated status
END

QUESTION 5
BEGIN
  CONSIDER: consistent language, avoid hype, easier validation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: tuple sequence type](https://docs.python.org/3.14/library/stdtypes.html#tuple)
- [GitHub Docs: Basic writing and formatting syntax](https://docs.github.com/en/get-started/writing-on-github)

## 🧭 Takeaways

- Project cards should be specific enough to review.
- Evidence and limitations belong together.
- A restrained card with proof is stronger than a loud card with vague claims.

