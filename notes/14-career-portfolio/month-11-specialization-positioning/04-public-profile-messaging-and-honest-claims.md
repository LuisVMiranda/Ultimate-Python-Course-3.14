# Public Profile Messaging And Honest Claims

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write specialization messaging that matches current evidence.
- Avoid privacy leaks in public profile text.
- Detect inflated claims before sharing a profile update.
- Use Python to review profile snippets for blocked wording.

## 🧠 Layman Explanation

Public profile text is a small sign on your workshop door. It should tell visitors what you are practicing, what you can show, and what kind of work interests you. It should not pretend the workshop is a certified factory.

> Key mental model: public messaging should be clear enough to help reviewers and modest enough to protect trust.

## 🌍 Why This Matters

Profiles, READMEs, and portfolio pages are public surfaces. They can help people understand your work, but they can also expose private facts or create claims your projects do not support. GitHub documentation reminds users that public profile details are visible to others, so learners should choose what they share deliberately.

| Weak Message | Stronger Message | Why It Is Better |
|---|---|---|
| "Python expert." | "Learning Python automation through local file and report projects." | Honest level and specific direction. |
| "Production-ready security tools." | "Practicing defensive validation and local log-review examples." | Avoids unsupported production claims. |
| "Built tools for real customer X." | "Built fictional/sanitized workflow examples." | Protects private relationships and data. |
| "Guaranteed hire-ready." | "Building evidence for junior Python roles." | Removes impossible promises. |

## 📚 Concept Walkthrough

Use this message pattern:

1. **Current focus:** "I am focusing on..."
2. **Evidence:** "My portfolio includes..."
3. **Boundary:** "These are local practice projects, not production approvals..."
4. **Next step:** "Next I am improving..."

This keeps the message useful without inflating it.

## 💻 Code Example

```python
import re


PRIVATE_MARKERS = ("password", "secret", "token", "real customer", "private repo", "internal host")
INFLATED_CLAIMS = ("expert", "guaranteed hire", "production-ready", "fully secure", "certified")


def blocked_terms(text: str, blocked: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [term for term in blocked if re.search(rf"\b{re.escape(term)}\b", lowered)]


def review_profile_message(text: str) -> list[str]:
    issues: list[str] = []
    if len(text.split()) < 20:
        issues.append("Add more context about focus, evidence, and boundaries.")
    if blocked_terms(text, PRIVATE_MARKERS):
        issues.append("Remove private or credential-like details.")
    if blocked_terms(text, INFLATED_CLAIMS):
        issues.append("Remove inflated claims.")
    if "learning" not in text.lower() and "building" not in text.lower():
        issues.append("Describe current learning or building activity.")
    return issues


message = (
    "I am learning Python automation through local file, report, and validation projects. "
    "My portfolio focuses on dry-run workflows, clear READMEs, and tests for fictional examples."
)

print(review_profile_message(message) or ["Message looks ready for human review."])
```

## ⚠️ Common Mistakes

- Using senior titles before the evidence supports them.
- Publishing private employer, customer, or repository details.
- Saying "secure" when the project only includes beginner safety checks.
- Turning a private learning roadmap into a public guarantee.
- Letting a script publish profile text without human review.

## 💡 Reminder

Public profile text should help a reviewer understand your direction, not pressure them to believe a claim you cannot prove.

## 🧼 Clean-Code Lens

- Keep blocked-term lists easy to review.
- Use raw strings for regular-expression patterns.
- Treat automated review as a helper, not a final judge.
- Avoid network calls or account automation in beginner profile tools.
- Keep privacy checks close to profile-generation logic.

## 🧪 Practice Tasks

1. Write a four-sentence profile message using focus, evidence, boundary, and next step.
2. Run the review function on a message that includes an inflated claim.
3. Add "senior-level" to the inflated-claim list.
4. Replace one private project detail with a fictional example.
5. Explain why human review is still required.

## ✅ Knowledge Check

1. What four parts make profile messaging safer and clearer?
2. Why are public profile details sensitive?
3. What does `re.escape()` protect in the example?
4. Why is "learning Python automation" more credible than "Python expert" for a beginner?
5. Why should a beginner tool avoid automatic profile publishing?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: focus, evidence, boundary, next step
END

QUESTION 2
BEGIN
  WATCH: public visibility, personal data, private work facts
END

QUESTION 3
BEGIN
  CONSIDER: literal blocked terms, regex special characters
END

QUESTION 4
BEGIN
  CONSIDER: current level, evidence match, honest scope
END

QUESTION 5
BEGIN
  WATCH: account safety, context, privacy, final judgment
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [GitHub Docs: About your profile](https://docs.github.com/en/account-and-profile/concepts/personal-profile)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- Strong profile messaging is specific, evidence-based, and modest.
- Public surfaces require privacy review.
- Automated checks can catch obvious wording risks.
- Honest claims build more trust than impressive unsupported labels.

