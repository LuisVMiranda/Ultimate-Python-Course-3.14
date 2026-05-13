# 04 - Results, Limitations, and Next Steps

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Describe project results without exaggeration.
- Connect each result to inspectable evidence.
- Write limitations that build trust.
- Plan next steps that are realistic and reviewable.
- Use Python to check result claims for unsupported or inflated language.

## 🧠 Layman Explanation

The ending of a technical story should not say, "Everything is done." Most useful projects are not finished forever.

A stronger ending says what improved, how you know, what still does not work, and what the next reviewable step should be.

> Mental model: results show what changed, limitations show what is still true, and next steps show what you would do with more time.

## 🌍 Why This Matters

Hiring reviewers and mentors look for honesty. A learner who can say "this local validator catches missing fields, but it does not sync across devices" sounds more credible than a learner who says "this solves productivity."

Good endings help the reader decide:

- what evidence to inspect,
- what risk remains,
- whether the learner understands the project boundary,
- what future work would improve the project.

## 📚 Concept Walkthrough

| Ending Element | Good Question | Weak Pattern To Avoid |
|---|---|---|
| Result | What changed and how do you know? | "It works perfectly" |
| Evidence | What can the reviewer inspect? | "Trust me" |
| Limitation | What is not solved? | Hiding all weaknesses |
| Next step | What should happen next? | "Add everything" |
| Boundary | What does this not prove? | "Job-ready guaranteed" |

## 💻 Code Example

This reviewer checks whether result claims have evidence and whether the ending avoids inflated claims.

```python
from dataclasses import dataclass


INFLATED_PHRASES = ("perfect", "guaranteed", "production ready", "enterprise grade", "job ready")


@dataclass(frozen=True)
class CaseStudyEnding:
    results: tuple[str, ...]
    evidence: tuple[str, ...]
    limitations: tuple[str, ...]
    next_steps: tuple[str, ...]
    boundary: str


def review_ending(ending: CaseStudyEnding) -> list[str]:
    findings: list[str] = []
    combined = " ".join([*ending.results, *ending.evidence, *ending.limitations, *ending.next_steps, ending.boundary]).lower()

    if len(ending.results) < 2:
        findings.append("include at least two results")
    if len(ending.evidence) < len(ending.results):
        findings.append("each result should have inspectable evidence")
    if len(ending.limitations) < 2:
        findings.append("include at least two limitations")
    if len(ending.next_steps) < 2:
        findings.append("include at least two next steps")
    if "does not prove" not in ending.boundary.lower():
        findings.append("boundary should state what the case study does not prove")

    for phrase in INFLATED_PHRASES:
        if phrase in combined:
            findings.append(f"inflated phrase found: {phrase}")

    return findings


ending = CaseStudyEnding(
    results=(
        "The validator catches missing learning topics before writing a public log.",
        "The report separates blockers from warnings for mentor feedback.",
    ),
    evidence=("unittest output", "sample JSON report"),
    limitations=("Local files only", "No account login or sync"),
    next_steps=("Add CSV export", "Add a dry-run preview for changed entries"),
    boundary="This case study does not prove hiring readiness, security approval, or production readiness.",
)

print(review_ending(ending))
```

The point is not to make the project sound small. The point is to make the evidence precise.

## ⚠️ Common Mistakes

- Claiming impact without evidence.
- Using words like "perfect" or "production ready" for a local learning project.
- Listing limitations so vaguely that they cannot guide future work.
- Writing next steps that are too broad to finish.
- Forgetting to state what the project does not prove.

## 💡 Reminder

Honest limitations are not a weakness. Unsupported claims are.

## 🧼 Clean-Code Lens

- Keep claim-review rules simple and explicit.
- Compare result count to evidence count.
- Treat inflated language as a blocker before publication.
- Store next steps as small reviewable tasks.
- Make boundaries visible in the generated story.

## 🧪 Practice Tasks

1. Write two results for a fictional README checker.
2. Add one evidence item for each result.
3. Add two limitations that are concrete, not vague.
4. Rewrite "This project is job ready" into an honest boundary.
5. Turn one large next step into two smaller next steps.

## ✅ Knowledge Check

1. Why should each result connect to evidence?
2. What makes a limitation useful?
3. Why are inflated phrases risky in portfolio writing?
4. What should a next step look like?
5. Why should a case study say what it does not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: inspectable proof, reviewer trust, no unsupported claim
END

QUESTION 2
BEGIN
  CONSIDER: concrete boundary, future action, risk awareness
END

QUESTION 3
BEGIN
  CONSIDER: misleading claim, trust loss, public portfolio risk
END

QUESTION 4
BEGIN
  CONSIDER: small task, reviewable, connected to limitation
END

QUESTION 5
BEGIN
  CONSIDER: honest scope, no guarantee, learning evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [GitHub Docs: Best practices for GitHub Docs](https://docs.github.com/en/contributing/writing-for-github-docs/best-practices-for-github-docs)

## 🧭 Takeaways

- Results need evidence.
- Limitations should be concrete and useful.
- Next steps should be small enough to review.
- A credible case study avoids inflated proof claims.

