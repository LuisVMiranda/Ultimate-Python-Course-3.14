# Structured Outputs And Schema Validation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why structured outputs are safer than free-form prose for applications.
- Define a small response contract for an assistant.
- Parse JSON safely with Python.
- Validate labels, confidence values, and next actions.
- Explain why schema support does not remove the need for application checks.

## 🧠 Layman Explanation

Free-form model output is like a paragraph in an email. A human can read it, but code has to guess where the label, confidence, and action are. Structured output is more like a form with named fields. The assistant still writes the content, but the application knows where each piece belongs.

If your program needs to route a ticket, create a report, or compare results, structured output is much easier to validate and test.

> Key mental model: structured output turns a model response into data your program can inspect.

## 🌍 Why This Matters

Production AI features rarely stop at displaying text. They store classifications, trigger workflows, show warnings, run evaluations, and compare versions. Those workflows need predictable data shapes.

Current LLM APIs can support JSON-oriented structured outputs, but professional Python code should still parse, validate, and reject unsafe values. The model is one layer. Your application owns the final decision.

## 📚 Concept Walkthrough

| Field | Expected Shape | Validation Rule |
|---|---|---|
| `label` | String | Must be an allowed support category |
| `confidence` | Number | Must be between `0.0` and `1.0` |
| `next_action` | String | Must be a human-reviewed recommendation |
| `safety_notes` | List of strings | Must not be empty for risky content |

Structured output is not only about JSON syntax. Valid JSON can still contain an unsupported label, unrealistic confidence, or unsafe action.

## 💻 Code Example

```python
import json
from dataclasses import dataclass
from typing import Any


ALLOWED_LABELS = {"billing", "login", "bug", "how_to"}
BLOCKED_ACTION_WORDS = {"refund", "delete", "password", "admin"}


@dataclass(frozen=True)
class TriageResult:
    label: str
    confidence: float
    next_action: str
    safety_notes: tuple[str, ...]


def parse_triage_result(raw_response: str) -> TriageResult:
    try:
        data = json.loads(raw_response)
    except json.JSONDecodeError as exc:
        raise ValueError("Model response was not valid JSON.") from exc

    if not isinstance(data, dict):
        raise ValueError("Model response must be a JSON object.")

    return validate_triage_data(data)


def validate_triage_data(data: dict[str, Any]) -> TriageResult:
    label = data.get("label")
    confidence = data.get("confidence")
    next_action = data.get("next_action")
    safety_notes = data.get("safety_notes")

    if label not in ALLOWED_LABELS:
        raise ValueError("Unsupported label returned by model.")
    if not isinstance(confidence, int | float) or not 0.0 <= confidence <= 1.0:
        raise ValueError("Confidence must be a number between 0 and 1.")
    if not isinstance(next_action, str) or len(next_action.strip()) < 10:
        raise ValueError("Next action must be a useful sentence.")
    if any(word in next_action.lower() for word in BLOCKED_ACTION_WORDS):
        raise ValueError("Next action appears to perform a restricted operation.")
    if not isinstance(safety_notes, list) or not all(isinstance(item, str) for item in safety_notes):
        raise ValueError("Safety notes must be a list of strings.")

    return TriageResult(
        label=label,
        confidence=float(confidence),
        next_action=next_action.strip(),
        safety_notes=tuple(note.strip() for note in safety_notes if note.strip()),
    )


raw = json.dumps(
    {
        "label": "login",
        "confidence": 0.82,
        "next_action": "Ask the agent to verify recent account-access history.",
        "safety_notes": ["No account change should happen automatically."],
    }
)

print(parse_triage_result(raw))
```

This example models the application-side guardrail. Even if an API provides structured outputs, your code still rejects values that do not match your business and safety rules.

## ⚠️ Common Mistakes

- Treating valid JSON as automatically safe.
- Forgetting to validate enum-like fields such as labels or action types.
- Letting the assistant recommend irreversible actions.
- Storing raw model responses without recording validation status.
- Building downstream workflows from free-form paragraphs.

## 💡 Reminder

Parse first, validate second, and only then allow the rest of the application to use the result.

## 🧼 Clean-Code Lens

- Keep response parsing separate from business validation.
- Use data classes for accepted internal records.
- Keep allowed labels and blocked actions explicit.
- Raise clear exceptions for rejected responses.
- Test malformed JSON, missing fields, unsupported labels, and unsafe actions.

## 🧪 Practice Tasks

1. Add a required `needs_human_review` boolean field.
2. Reject confidence values below `0.4` unless `needs_human_review` is true.
3. Add a test response with an unsupported label.
4. Add a test response with valid JSON but an unsafe next action.
5. Explain why structured outputs are useful for evaluations.

## ✅ Knowledge Check

1. Why is free-form prose harder for code to use?
2. What is the difference between JSON parsing and business validation?
3. Why can a valid JSON response still be unsafe?
4. Why should labels be allowlisted?
5. What should happen when validation fails?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: data.get, isinstance bool, accepted record field
END

TASK 2
BEGIN
  CONSIDER: low confidence, review flag, reject or route
END

TASK 3
BEGIN
  CONSIDER: label outside allowed set, ValueError
END

TASK 4
BEGIN
  CONSIDER: blocked action word, restricted operation, rejection
END

TASK 5
BEGIN
  CONSIDER: comparable fields, pass/fail checks, aggregate metrics
END
```

## 🔗 Resources

- [Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 documentation: `typing`](https://docs.python.org/3.14/library/typing.html)
- [OpenAI API documentation: Structured Outputs](https://platform.openai.com/docs/guides/structured-outputs?api-mode=responses)
- [JSON Schema documentation](https://json-schema.org/learn/getting-started-step-by-step)

## 🧭 Takeaways

- Structured outputs make assistant results easier to inspect and test.
- JSON syntax is only the first check.
- Application validation protects labels, actions, confidence, and safety policy.
- Rejected responses should be treated as normal failure cases, not surprises.
