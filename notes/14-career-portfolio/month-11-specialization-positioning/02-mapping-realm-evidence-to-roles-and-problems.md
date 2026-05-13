# Mapping Realm Evidence To Roles And Problems

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Connect Python projects to real professional problems.
- Describe evidence without exaggerating what a project proves.
- Map course realms to beginner-friendly role signals.
- Generate a small evidence table from structured Python data.

## 🧠 Layman Explanation

Portfolio evidence is not a pile of screenshots. It is a set of clues that helps a reviewer answer, "What kinds of problems can this person practice solving?"

> Key mental model: projects become stronger when they are attached to a problem, a user, and a boundary.

## 🌍 Why This Matters

A project named "CSV Cleaner" is easy to ignore. A project described as "a local CSV validation tool that detects missing columns before an operations report is shared" gives a clearer workplace signal. The code may be similar, but the framing helps the reviewer understand why it exists.

| Realm | Professional Problem | Portfolio Evidence |
|---|---|---|
| Automation | repetitive manual work | dry-run script, log output, safe rerun notes. |
| Web | user-facing workflows | validation, routes, error handling, auth boundaries. |
| Data | messy decision inputs | cleaning report, assumptions, reproducible chart. |
| Testing | fragile behavior | regression tests, bug notes, clear failure messages. |
| Packaging | hard-to-run projects | install notes, CLI entry point, release checklist. |

## 📚 Concept Walkthrough

A useful evidence statement has this shape:

1. **Problem:** what pain or risk exists?
2. **Project:** what did you build or practice?
3. **Proof:** what visible artifact supports the claim?
4. **Boundary:** what does the project not prove yet?

The boundary matters. A project can show careful practice without pretending to be production-grade.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class EvidenceItem:
    realm: str
    problem: str
    project: str
    proof: str
    boundary: str


def render_evidence_table(items: list[EvidenceItem]) -> str:
    lines = [
        "| Realm | Problem | Project | Proof | Boundary |",
        "|---|---|---|---|---|",
    ]
    for item in items:
        lines.append(f"| {item.realm} | {item.problem} | {item.project} | {item.proof} | {item.boundary} |")
    return "\n".join(lines)


evidence = [
    EvidenceItem(
        realm="Testing and Quality",
        problem="A small utility needs confidence before refactoring.",
        project="Fictional invoice parser with regression tests.",
        proof="README section plus passing local unittest output.",
        boundary="Does not prove coverage of every accounting rule.",
    ),
    EvidenceItem(
        realm="Automation",
        problem="Reports are renamed manually and inconsistently.",
        project="Dry-run file organizer for fictional report names.",
        proof="Sample plan output and safety checklist.",
        boundary="Does not touch real company folders.",
    ),
]

print(render_evidence_table(evidence))
```

## ⚠️ Common Mistakes

- Listing technologies without explaining the problem.
- Claiming a project proves readiness for a role by itself.
- Hiding limitations instead of naming them professionally.
- Using real customer, employer, or private repository details.
- Forgetting that tests, docs, and safety notes are also evidence.

## 💡 Reminder

Evidence gets clearer when each project answers: "What problem did this practice help me understand?"

## 🧼 Clean-Code Lens

- Store evidence fields separately instead of building one long string.
- Keep rendering logic small and predictable.
- Use fictional or sanitized examples.
- Make boundaries explicit in the same table as proof.
- Avoid generating public text automatically from private notes.

## 🧪 Practice Tasks

1. Pick two completed course projects and write one evidence item for each.
2. Add a `target_role_signal` field to the dataclass.
3. Rewrite one weak project title into a problem-focused statement.
4. Add a boundary that prevents an overclaim.
5. Explain why documentation can be portfolio evidence.

## ✅ Knowledge Check

1. What four parts make an evidence statement useful?
2. Why is a boundary valuable in portfolio writing?
3. What does the table renderer separate from the data?
4. Why should private work details be sanitized?
5. How can tests support a specialization signal?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: problem, project, proof, boundary
END

QUESTION 2
BEGIN
  CONSIDER: honesty, trust, scope, reviewer expectations
END

QUESTION 3
BEGIN
  CONSIDER: structured data, Markdown formatting, output concern
END

QUESTION 4
BEGIN
  WATCH: customers, employers, private repos, secrets
END

QUESTION 5
BEGIN
  CONSIDER: repeatable behavior, regression protection, review confidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- Projects need problem framing to become strong evidence.
- Boundaries protect trust by explaining what the project does not prove.
- Evidence can include code, tests, docs, reports, and review notes.
- Sanitized examples are safer than private workplace details.

