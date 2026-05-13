# Operational Safety, Cost, And Privacy

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify operational risks in LLM assistant features.
- Redact simple sensitive patterns before prompt construction.
- Explain latency, cost, rate-limit, and logging concerns.
- Decide when an assistant should refuse or route to human review.
- Create a safe report record without storing raw private text.

## 🧠 Layman Explanation

An assistant prototype can feel impressive on a laptop, but real use adds pressure: many users, repeated requests, sensitive data, cost limits, slow responses, and logs that may accidentally preserve private text.

Operational safety means asking, "What happens when this feature runs every day with real people and real data?"

> Key mental model: an LLM assistant is a product surface, so privacy, cost, latency, and failure handling are part of the design.

## 🌍 Why This Matters

AI application developers are often judged by how responsibly they handle risk. A useful assistant should avoid leaking secrets, avoid pretending to know what it does not know, stay within budget, and leave enough evidence for debugging without storing private text unnecessarily.

This lesson focuses on practical habits: redaction, safe logging, review routing, and small report records.

## 📚 Concept Walkthrough

| Risk | What Can Go Wrong | Safer Habit |
|---|---|---|
| Privacy | Prompt includes emails or tokens | Redact before model calls |
| Cost | Every request is sent repeatedly | Cache safe deterministic work |
| Latency | User waits too long | Keep prompts concise and scoped |
| Rate limits | Too many requests fail | Retry carefully and degrade gracefully |
| Logging | Raw tickets enter logs | Store IDs, labels, and validation status |
| Automation | Assistant takes irreversible action | Require human review |

Some risks need policy decisions, not just code. For example, whether private customer text may be sent to a third-party API depends on consent, contracts, region, and company rules.

## 💻 Code Example

```python
import re
from dataclasses import dataclass


EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
TOKEN_PATTERN = re.compile(r"\b(?:sk|tok|key)_[A-Za-z0-9_-]{8,}\b")


@dataclass(frozen=True)
class SafePromptInput:
    ticket_id: str
    redacted_text: str
    redaction_count: int


@dataclass(frozen=True)
class AssistantReport:
    ticket_id: str
    label: str
    validation_status: str
    needs_human_review: bool
    redaction_count: int


def redact_ticket_text(text: str) -> tuple[str, int]:
    redacted = text
    redacted, email_count = EMAIL_PATTERN.subn("[REDACTED_EMAIL]", redacted)
    redacted, token_count = TOKEN_PATTERN.subn("[REDACTED_TOKEN]", redacted)
    return redacted, email_count + token_count


def prepare_safe_prompt_input(ticket_id: str, ticket_text: str) -> SafePromptInput:
    if not ticket_id.startswith("demo-"):
        raise ValueError("Only synthetic demo IDs are allowed in this lesson.")
    redacted_text, redaction_count = redact_ticket_text(ticket_text)
    if len(redacted_text.strip()) < 20:
        raise ValueError("Ticket text is too short after redaction.")
    return SafePromptInput(ticket_id, redacted_text, redaction_count)


def create_report(
    prompt_input: SafePromptInput,
    *,
    label: str,
    validation_status: str,
    needs_human_review: bool,
) -> AssistantReport:
    return AssistantReport(
        ticket_id=prompt_input.ticket_id,
        label=label,
        validation_status=validation_status,
        needs_human_review=needs_human_review,
        redaction_count=prompt_input.redaction_count,
    )


safe_input = prepare_safe_prompt_input(
    "demo-404",
    "Please help user alex@example.com. Their token is sk_demoSECRET123.",
)

report = create_report(
    safe_input,
    label="login",
    validation_status="validated",
    needs_human_review=True,
)

print(safe_input.redacted_text)
print(report)
```

This is not a full privacy system. It shows a professional default: reduce sensitive content before prompt construction and keep public reports small.

## ⚠️ Common Mistakes

- Logging full prompts and full model responses by default.
- Assuming redaction catches every possible secret.
- Retrying failed requests without limits.
- Ignoring cost until a demo becomes popular.
- Letting an assistant perform refunds, password resets, or deletions directly.

## 💡 Reminder

If an assistant touches private data or real decisions, design the failure path before designing the happy path.

## 🧼 Clean-Code Lens

- Put redaction in a named function with tests.
- Store report metadata instead of raw text when possible.
- Keep review flags explicit.
- Avoid hidden retries inside unrelated helper functions.
- Document what redaction does not cover.

## 🧪 Practice Tasks

1. Add a phone-number redaction pattern for a simple U.S.-style number.
2. Add a `latency_ms` field to `AssistantReport`.
3. Create a report status for rejected model output.
4. Explain when redaction is not enough for legal or company policy.
5. Write three examples of actions that must require human approval.

## ✅ Knowledge Check

1. Why should logs avoid raw ticket text?
2. What does redaction reduce but not guarantee?
3. Why are cost and latency part of assistant design?
4. Why should retries have limits?
5. Why should irreversible account actions require human review?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: regex, subn, count added to total
END

TASK 2
BEGIN
  CONSIDER: report field, report constructor, non-negative number
END

TASK 3
BEGIN
  CONSIDER: validation_status value, rejected output, no raw response
END

TASK 4
BEGIN
  CONSIDER: consent, contracts, region, sensitive categories, policy
END

TASK 5
BEGIN
  CONSIDER: refund, delete account, reset credential, change billing
END
```

## 🔗 Resources

- [Python 3.14 documentation: `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 documentation: `logging`](https://docs.python.org/3.14/library/logging.html)
- [OpenAI API documentation: Text generation and Responses API](https://platform.openai.com/docs/guides/text)
- [OWASP Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

## 🧭 Takeaways

- Operational safety includes privacy, cost, latency, rate limits, logs, and review paths.
- Redaction helps but does not replace policy and consent.
- Public reports should avoid raw private text.
- Human review is a feature when the assistant reaches risky boundaries.
