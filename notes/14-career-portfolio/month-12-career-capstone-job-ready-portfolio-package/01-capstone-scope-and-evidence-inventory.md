# Capstone Scope And Evidence Inventory

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a final portfolio package should prove.
- Separate evidence from promises, opinions, and unfinished ideas.
- Build a small local inventory of portfolio artifacts with Python.
- Identify privacy and claim boundaries before public sharing.

## 🧠 Layman Explanation

A portfolio package is like a neatly labeled folder for a hiring conversation. It does not magically make the work stronger. It helps another person see what you built, why it matters, how you tested it, and what limits still exist.

> Key mental model: the package should make evidence easy to inspect, not make claims bigger than the evidence.

## 🌍 Why This Matters

After months of projects, learners often have many files but no clear story. A reviewer needs to see a small set of useful projects, each with proof: code, README, tests, screenshots or outputs, and honest limitations. This is useful for junior applications, internships, freelance conversations, and self-review.

| Portfolio Item | Evidence It Provides | Risk If Missing |
|---|---|---|
| Project summary | Explains purpose and user value | Reviewer cannot tell why it exists. |
| README | Shows setup, usage, and limits | Project feels unfinished. |
| Tests or checks | Shows reliability habits | Claims are hard to trust. |
| Case study note | Shows thinking and tradeoffs | Work looks like copied code. |
| Privacy boundary | Protects sensitive details | Public artifact may expose private facts. |

## 📚 Concept Walkthrough

Start by inventorying what exists. A good inventory does not decide everything yet. It records candidate projects, proof artifacts, and concerns. Later lessons will narrow and polish the package.

Use these categories:

- **Project**: the thing you built or practiced.
- **Problem**: the practical need it addresses.
- **Proof**: the artifacts that let someone inspect it.
- **Limit**: what the project does not prove yet.
- **Next action**: the smallest improvement before sharing.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class EvidenceItem:
    project: str
    problem: str
    proof: tuple[str, ...]
    limit: str
    next_action: str


def inventory_status(item: EvidenceItem) -> str:
    if len(item.proof) >= 3 and "not" in item.limit.lower():
        return "ready_for_review"
    return "needs_more_evidence"


items = [
    EvidenceItem(
        project="Fictional CSV Reconciliation Tool",
        problem="Compares local CSV rows and reports mismatches for practice data.",
        proof=("README", "unit tests", "sample output"),
        limit="Not connected to real bank accounts or real customer data.",
        next_action="Add one screenshot or copied terminal output.",
    ),
    EvidenceItem(
        project="Practice Portfolio Index",
        problem="Organizes sanitized project summaries into one review page.",
        proof=("README",),
        limit="Not a public deployment.",
        next_action="Add tests for missing summaries.",
    ),
]

for item in items:
    print(item.project, inventory_status(item))
```

## ⚠️ Common Mistakes

- Listing every exercise instead of selecting the strongest evidence.
- Writing "job-ready" without explaining what has been reviewed.
- Including real names, customer details, tokens, private repository names, or internal paths.
- Treating an unfinished idea as a finished project.
- Forgetting to describe what the project does not prove.

## 💡 Reminder

A small honest inventory beats a large impressive-sounding list that a reviewer cannot verify.

## 🧼 Clean-Code Lens

- Use structured data instead of loose notes when you need repeatable review.
- Keep status rules simple and explainable.
- Store proof as a tuple so each artifact is explicit.
- Avoid reading from live accounts or private folders in beginner career tools.
- Keep examples fictional or sanitized.

## 🧪 Practice Tasks

1. Write three candidate portfolio projects from previous course realms.
2. Add at least three proof artifacts for the strongest project.
3. Write one limit statement for each project.
4. Mark any item that includes private or real customer data as unsafe to share.
5. Choose one next action that would improve review readiness this week.

## ✅ Knowledge Check

1. What is the difference between evidence and a claim?
2. Why should the package include project limits?
3. What makes a proof artifact more useful than a vague project title?
4. Why should private facts be removed before public sharing?
5. What does the code example use to decide whether an item is ready for review?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: observable artifact, statement about ability, reviewer trust
END

QUESTION 2
BEGIN
  WATCH: scope, honesty, avoiding inflated promises
END

QUESTION 3
BEGIN
  CONSIDER: README, tests, sample output, inspectable behavior
END

QUESTION 4
BEGIN
  WATCH: privacy, consent, credentials, customer details
END

QUESTION 5
BEGIN
  CONSIDER: proof count, explicit limit with not
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [GitHub Docs: Writing on GitHub](https://docs.github.com/en/get-started/writing-on-github)

## 🧭 Takeaways

- A portfolio package starts with evidence inventory.
- Every strong project needs proof, context, and limits.
- Privacy review belongs at the beginning, not after publishing.
- Local structured data can make career review repeatable and safer.
