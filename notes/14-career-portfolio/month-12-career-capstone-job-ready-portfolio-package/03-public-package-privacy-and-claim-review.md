# Public Package Privacy And Claim Review

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Review a portfolio package for privacy and overclaiming risks.
- Recognize words that create unsupported career, security, or production claims.
- Use a local Python scanner to flag risky wording.
- Explain why human review must happen before public sharing.

## 🧠 Layman Explanation

Before sharing a portfolio, imagine reading it out loud in front of a previous employer, a customer, and a technical reviewer. If a sentence exposes private facts or promises more than the work proves, it needs revision.

> Key mental model: public career writing should be clear, specific, and safe enough to stand behind.

## 🌍 Why This Matters

Portfolio writing can accidentally reveal secrets or inflate claims. A learner may mention a real client, an internal hostname, a token-like value, or a private repository name. They may also write "production-ready" or "fully secure" because it sounds professional. Those phrases can damage trust when the evidence does not support them.

| Risk Type | Example To Avoid | Safer Direction |
|---|---|---|
| Credential exposure | API token, password, secret key | Remove completely |
| Private identity | Real customer or coworker names | Use fictional or sanitized examples |
| Internal system detail | Internal host or private repo path | Describe the pattern generically |
| Inflated career claim | Guaranteed hiring, senior-level | Explain learning evidence |
| Inflated technical claim | Fully secure, production-ready | Explain tested scope and limits |

## 📚 Concept Walkthrough

A privacy and claim review checks three layers:

1. **Sensitive markers**: words that may indicate secrets or private facts.
2. **Unsafe actions**: automatic applying, messaging, scraping, or publishing.
3. **Inflated claims**: promises that the evidence cannot prove.

This scan is not perfect. It catches obvious risks and reminds the learner to do a careful human pass.

## 💻 Code Example

```python
PRIVATE_MARKERS = ("password", "secret", "token", "real customer", "private repo", "internal host")
UNSAFE_ACTIONS = ("apply automatically", "message recruiters", "publish automatically")
INFLATED_CLAIMS = ("guaranteed hiring", "senior-level", "fully secure", "production-ready")


def find_terms(text: str, terms: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [term for term in terms if term in lowered]


def review_public_text(text: str) -> dict[str, list[str]]:
    return {
        "private_markers": find_terms(text, PRIVATE_MARKERS),
        "unsafe_actions": find_terms(text, UNSAFE_ACTIONS),
        "inflated_claims": find_terms(text, INFLATED_CLAIMS),
    }


sample = "This sanitized project is practice evidence, not production-ready proof."
report = review_public_text(sample)
print(report)
```

## ⚠️ Common Mistakes

- Treating a keyword scanner as a complete security review.
- Leaving real customer context in screenshots, sample data, or issue notes.
- Claiming a tool is fully secure because it has some validation.
- Automating public profile updates from generated text.
- Forgetting that private repository names can reveal private work.

## 💡 Reminder

The safest portfolio package is one that a human reviews before any public post, application, or profile update.

## 🧼 Clean-Code Lens

- Keep blocked term lists visible and easy to update.
- Normalize text once with `.lower()` before matching.
- Return structured reports instead of printing only warnings.
- Use scanners as guardrails, not as permission to publish.
- Avoid shell commands, live network calls, and account automation in career examples.

## 🧪 Practice Tasks

1. Scan one project summary for private markers.
2. Rewrite one inflated claim into a modest evidence statement.
3. Add two more blocked terms that match your own risk concerns.
4. Explain why "not production-ready proof" is safer than "production-ready."
5. Create a manual review checklist for screenshots and sample files.

## ✅ Knowledge Check

1. Why can the phrase "fully secure" be risky in a beginner portfolio?
2. What are the three risk layers in the review scanner?
3. Why should generated text not be published automatically?
4. What does `find_terms()` return when no terms are found?
5. Why are screenshots and sample files part of privacy review?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  WATCH: unsupported security claim, evidence limit, trust
END

QUESTION 2
BEGIN
  CONSIDER: private markers, unsafe actions, inflated claims
END

QUESTION 3
BEGIN
  WATCH: human review, account safety, public reputation
END

QUESTION 4
BEGIN
  CONSIDER: empty list, no matched terms
END

QUESTION 5
BEGIN
  WATCH: visible names, paths, tokens, real data
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [GitHub Docs: About secret scanning](https://docs.github.com/en/code-security/secret-scanning/about-secret-scanning)

## 🧭 Takeaways

- Public portfolio text needs privacy and claim review.
- Keyword scanning catches obvious risks but does not replace judgment.
- Avoid automatic publishing or outreach from generated career tools.
- Modest evidence statements are stronger than unsupported promises.
