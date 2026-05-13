# Data Product Requirements And Privacy Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define data requirements for a small AI application.
- Separate approved source content from private user input.
- Build lightweight validation for questions and source documents.
- Redact simple sensitive patterns before monitoring.
- Explain why data boundaries matter in portfolio projects.

## 🧠 Layman Explanation

An AI app is only as trustworthy as the information it is allowed to use. Think of the app like a new support agent. You would not hand that agent every private database table on day one. You would give approved policies, clear rules, and a supervisor.

Data requirements are those rules written down: what comes in, what sources are trusted, what must never be logged, and what the app should refuse.

> Key mental model: data boundaries tell the app what it may know, what it may remember, and what it must forget.

## 🌍 Why This Matters

AI applications often mix several kinds of information: public help articles, private user questions, model outputs, evaluation notes, and monitoring records. Professional systems separate these because each category has different risk.

For the capstone, the source notes are approved knowledge. User questions are temporary input. Monitoring events should keep counts and statuses, not raw sensitive text.

## 📚 Concept Walkthrough

| Data Type | Example | Rule |
|---|---|---|
| Approved source | Refund policy note | Can be retrieved and cited |
| User input | "I cannot log in; email me at..." | Validate and avoid raw logging |
| Assistant output | Draft answer | Validate before display |
| Evaluation case | Known question and expected source | Store as test data |
| Monitoring event | status, source count, redaction count | Keep aggregate and privacy-preserving |

Good data requirements make the rest of the project simpler. The architecture can enforce what the brief promises.

## 💻 Code Example

```python
from dataclasses import dataclass
import re


EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
TOKEN_PATTERN = re.compile(r"\b(?:sk|tok|key)_[A-Za-z0-9_-]{8,}\b")
MAX_QUESTION_LENGTH = 500


@dataclass(frozen=True)
class SourceDocument:
    source_id: str
    title: str
    body: str


@dataclass(frozen=True)
class UserQuestion:
    request_id: str
    text: str


def validate_source(document: SourceDocument) -> None:
    if not document.source_id.replace("-", "").isalnum():
        raise ValueError("source_id_must_be_slug_like")
    if len(document.title.strip()) < 5:
        raise ValueError("title_too_short")
    if len(document.body.strip()) < 40:
        raise ValueError("body_too_short")


def validate_question(question: UserQuestion) -> None:
    if not question.request_id.startswith("req-demo-"):
        raise ValueError("invalid_request_id")
    cleaned = question.text.strip()
    if len(cleaned) < 10:
        raise ValueError("question_too_short")
    if len(cleaned) > MAX_QUESTION_LENGTH:
        raise ValueError("question_too_long")


def redact_for_monitoring(text: str) -> tuple[str, int]:
    redacted = text
    redacted, email_count = EMAIL_PATTERN.subn("[REDACTED_EMAIL]", redacted)
    redacted, token_count = TOKEN_PATTERN.subn("[REDACTED_TOKEN]", redacted)
    return redacted, email_count + token_count


if __name__ == "__main__":
    source = SourceDocument(
        "refund-rules",
        "Refund Rules",
        "Refund requests must be reviewed by billing staff before approval.",
    )
    question = UserQuestion(
        "req-demo-001",
        "Can you help with a refund? My email is learner@example.com",
    )
    validate_source(source)
    validate_question(question)
    redacted, count = redact_for_monitoring(question.text)
    print(redacted)
    print({"redactions": count})
```

This example does not claim to solve every privacy problem. It teaches the boundary: validate before processing, redact before monitoring, and keep raw private text out of long-lived records.

## ⚠️ Common Mistakes

- Treating user input and approved source material as the same kind of data.
- Logging full questions because it is convenient during debugging.
- Accepting source documents without IDs, titles, or minimum content quality.
- Using redaction as the only privacy control.
- Letting source IDs come from arbitrary user input without validation.

## 💡 Reminder

Do not wait until deployment to decide what data is sensitive. Privacy boundaries belong in the first working version.

## 🧼 Clean-Code Lens

- Use small validation functions with clear failure reasons.
- Keep redaction separate from validation.
- Prefer immutable dataclasses for records passed between boundaries.
- Store monitoring facts, not raw private text.
- Make source IDs stable so evaluation cases can reference them.

## 🧪 Practice Tasks

1. Add a `category` field to `SourceDocument` and validate it against an allowlist.
2. Add a question-length bucket function for monitoring.
3. Write three examples of data that should not be stored in a portfolio app log.
4. Add a rule that refuses questions containing a fake access token.
5. Design one evaluation case that checks privacy behavior.

## ✅ Knowledge Check

1. Why should approved source content and user input have different rules?
2. What does redaction protect, and what does it not fully protect?
3. Why should source documents have stable IDs?
4. What is dangerous about logging raw questions?
5. Where should validation happen in the data flow?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  COMPARE: trusted source, temporary private input, different retention
END

QUESTION 2
BEGIN
  PROTECTS: common sensitive patterns
  DOES_NOT_REPLACE: consent, minimization, access control, review
END

QUESTION 3
BEGIN
  CONSIDER: citations, repeatable tests, source boundary
END

QUESTION 4
BEGIN
  WATCH: sensitive data, debugging habit, long-term exposure
END

QUESTION 5
BEGIN
  PLACE: before retrieval, before model call, before monitoring
END
```

## 🔗 Resources

- [Official Python documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: json security note](https://docs.python.org/3.14/library/json.html)
- [OpenAI documentation: Safety best practices](https://platform.openai.com/docs/guides/safety-best-practices)

## 🧭 Takeaways

- Data requirements are engineering constraints, not paperwork.
- Privacy-preserving monitoring starts with data minimization.
- Stable source records make retrieval and evaluation easier to test.
