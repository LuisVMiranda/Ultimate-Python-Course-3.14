# 04 - Evidence, Limitations, and Privacy Notes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Add evidence notes that support README claims.
- Document limitations without making the project look careless.
- Identify privacy risks in public README content.
- Separate sample data from real personal or client data.
- Use Python to scan README text for risky markers.

## 🧠 Layman Explanation

A polished README should not only say what the project does. It should also say how you checked it and where the boundaries are. This is like labeling a bridge model: it may be carefully built, but it is still a model, not a bridge people should drive across.

Limitations are not shameful. They are part of honest engineering communication.

> Mental model: evidence builds trust; limitations keep trust from turning into overconfidence.

## 🌍 Why This Matters

Public repositories can accidentally expose secrets, personal details, internal paths, customer names, screenshots, or private business logic. Even when the project is fictional, the README should model safe habits.

| README Item | Good Practice | Risky Practice |
|---|---|---|
| Test evidence | "Unit tests cover missing fields and private markers." | "Fully tested." |
| Sample data | Fictional names and small examples | Real customer or employer data |
| Limitations | "No authentication or remote sync." | No limitations section |
| Privacy note | "Do not commit `.env` or real logs." | Screenshots with secrets |
| Status | "Learning project" or "practice prototype" | "Production ready" without proof |

## 📚 Concept Walkthrough

| Concept | Meaning | README Use |
|---|---|---|
| Evidence | What supports a claim | Tests, sample output, screenshots, checks |
| Limitation | Known boundary | Not deployed, no auth, local-only |
| Privacy note | Public-sharing warning | No secrets, no real personal data |
| Safe sample | Fictional training data | Repeatable examples without exposure |

Evidence should be specific. "Includes five unit tests" is better than "well tested" because it tells the reader what kind of evidence exists.

## 💻 Code Example

This scanner looks for risky public README language. It blocks common private markers and inflated claims.

```python
PRIVATE_MARKERS = ("password", "secret", "token", ".env", "customer:", "home address")
INFLATED_CLAIMS = ("production ready", "guaranteed", "unbreakable", "expert-level")


def scan_public_readme(markdown: str) -> list[str]:
    lowered = markdown.lower()
    problems: list[str] = []
    for marker in PRIVATE_MARKERS:
        if marker in lowered:
            problems.append(f"private marker found: {marker}")
    for claim in INFLATED_CLAIMS:
        if claim in lowered:
            problems.append(f"inflated claim found: {claim}")
    if "## limitations" not in lowered:
        problems.append("missing limitations section")
    if "## evidence" not in lowered:
        problems.append("missing evidence section")
    return problems


readme = """# Study Ledger

## Evidence

- Includes unit tests for required fields and private-marker blocking.

## Limitations

- Local-only learning project.
- Does not sync to a remote service.
"""

print(scan_public_readme(readme))
```

The scanner is a safety net, not a legal review. It catches obvious risks before a learner commits a README publicly.

## ⚠️ Common Mistakes

- Saying "fully tested" without naming what was tested.
- Using real workplace examples in public sample data.
- Including screenshots that reveal usernames, emails, file paths, or tokens.
- Treating limitations as failure instead of honest status.
- Letting generated logs become public without review.

## 💡 Reminder

A README can be confident and honest at the same time.

## 🧼 Clean-Code Lens

- Keep private-marker lists easy to audit.
- Scan lowercased text so checks are predictable.
- Return all problems instead of stopping at the first one.
- Prefer explicit limitations over vague disclaimers.
- Do not teach scripts that upload, publish, or rewrite Git history automatically.

## 🧪 Practice Tasks

1. Write an evidence section for a project that has three unit tests and one sample output file.
2. Write a limitations section for a local-only CLI.
3. Add `api key` to the private marker list.
4. Explain why a README scanner cannot prove a project is secure.

## ✅ Knowledge Check

1. Why are limitations useful in a portfolio README?
2. What is the difference between evidence and a claim?
3. Why should sample data be fictional?
4. Why does the scanner collect all problems?
5. What kind of review is still needed after the scanner passes?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: scope, trust, honest status
END

QUESTION 2
BEGIN
  CONSIDER: statement, support, tests, sample output
END

QUESTION 3
BEGIN
  CONSIDER: privacy, consent, public repository
END

QUESTION 4
BEGIN
  CONSIDER: full revision list, efficient proofreading
END

QUESTION 5
BEGIN
  CONSIDER: human judgment, technical accuracy, security context
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
- [Git documentation: gitignore](https://git-scm.com/docs/gitignore)

## 🧭 Takeaways

- Evidence should be specific and reviewable.
- Limitations protect the reader from false assumptions.
- Public README content must avoid secrets and private personal data.
- Automated scans help, but they do not replace careful review.

