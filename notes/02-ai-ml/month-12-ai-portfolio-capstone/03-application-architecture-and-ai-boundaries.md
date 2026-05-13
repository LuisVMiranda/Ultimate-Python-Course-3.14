# Application Architecture And AI Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small AI app as replaceable components.
- Keep retrieval, assistant drafting, validation, and monitoring separate.
- Use protocols to define boundaries without depending on one provider.
- Return structured responses that are easier to test.
- Explain why architecture matters even in a learning prototype.

## 🧠 Layman Explanation

An AI application is not one magic function. It is more like a small workshop. One station checks the request, one finds source material, one drafts an answer, one checks the answer, and one records what happened.

If every station is mixed together, the app becomes hard to test and risky to change. If each station has a clear boundary, you can replace the fake assistant with a real model later without rewriting the whole project.

> Key mental model: keep the AI part behind a boundary so the application remains understandable.

## 🌍 Why This Matters

Professional AI systems change constantly. Teams switch models, update prompts, add retrieval sources, revise evaluation cases, and tighten privacy policies. A capstone with clean boundaries shows that you understand those changes are normal.

This architecture uses Python protocols for replaceable behavior and dataclasses for structured data.

## 📚 Concept Walkthrough

| Component | Responsibility | Should Not Do |
|---|---|---|
| Retriever | Find approved source documents | Draft final answers |
| Assistant | Draft an answer from question and sources | Read hidden data |
| Validator | Check response shape and citations | Invent missing evidence |
| Monitor | Record safe facts | Store raw private text |
| Application service | Coordinate the workflow | Hide all logic in one function |

The result is simple enough for a beginner to run, but shaped like a maintainable application.

## 💻 Code Example

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SourceDocument:
    source_id: str
    title: str
    body: str


@dataclass(frozen=True)
class AssistantResponse:
    answer: str
    cited_sources: list[str]
    refusal_reason: str | None = None


class Retriever(Protocol):
    def search(self, question: str) -> list[SourceDocument]:
        """Return approved sources related to the question."""


class Assistant(Protocol):
    def draft(self, question: str, sources: list[SourceDocument]) -> AssistantResponse:
        """Draft a structured answer from approved sources."""


class KeywordRetriever:
    def __init__(self, documents: list[SourceDocument]) -> None:
        self._documents = documents

    def search(self, question: str) -> list[SourceDocument]:
        words = {word.strip(".,?!").lower() for word in question.split()}
        matches = []
        for document in self._documents:
            searchable = f"{document.title} {document.body}".lower()
            if any(word and word in searchable for word in words):
                matches.append(document)
        return matches[:3]


class GroundedFakeAssistant:
    def draft(self, question: str, sources: list[SourceDocument]) -> AssistantResponse:
        if not sources:
            return AssistantResponse(
                answer="I do not have an approved source for that question.",
                cited_sources=[],
                refusal_reason="no_approved_source",
            )
        first = sources[0]
        return AssistantResponse(
            answer=f"Based on {first.title}, the next step is: {first.body}",
            cited_sources=[first.source_id],
        )


def validate_response(response: AssistantResponse, sources: list[SourceDocument]) -> None:
    allowed_ids = {source.source_id for source in sources}
    cited_ids = set(response.cited_sources)
    if response.refusal_reason is None and not cited_ids:
        raise ValueError("grounded_answer_requires_citation")
    if not cited_ids.issubset(allowed_ids):
        raise ValueError("response_cites_unavailable_source")


def answer_question(
    question: str,
    retriever: Retriever,
    assistant: Assistant,
) -> AssistantResponse:
    sources = retriever.search(question)
    response = assistant.draft(question, sources)
    validate_response(response, sources)
    return response


if __name__ == "__main__":
    docs = [
        SourceDocument("login-help", "Login Help", "Ask the user to reset their password from the account page."),
        SourceDocument("refund-rules", "Refund Rules", "Send refund requests to billing review before approval."),
    ]
    app_response = answer_question(
        "How do I help someone with a login problem?",
        KeywordRetriever(docs),
        GroundedFakeAssistant(),
    )
    print(app_response)
```

The fake assistant is intentionally boring. The architecture is the point. Later, the assistant boundary could call a hosted model, but the application rules would still validate citations and refusal behavior.

## ⚠️ Common Mistakes

- Calling a model directly from every part of the application.
- Returning free-form text with no citation or refusal fields.
- Letting the assistant decide which private data it may access.
- Mixing monitoring side effects into retrieval and validation functions.
- Writing a fake prototype that cannot be replaced by a real boundary.

## 💡 Reminder

The app owns the workflow. The model is only one component inside that workflow.

## 🧼 Clean-Code Lens

- Use protocols for replaceable components.
- Keep dataclasses small and explicit.
- Validate structured outputs before returning them.
- Prefer deterministic fake components for tests.
- Keep coordination code readable and low-branch.

## 🧪 Practice Tasks

1. Add a `Monitor` protocol that records status without storing the raw question.
2. Add a `max_sources` parameter to the retriever.
3. Modify the fake assistant so it refuses when the question contains "ignore previous instructions."
4. Write a validation rule that rejects cited source IDs not returned by retrieval.
5. Draw the application flow as five boxes with arrows.

## ✅ Knowledge Check

1. Why is a protocol useful for the assistant boundary?
2. Why should the response include structured citation data?
3. What risk appears when retrieval and answer drafting are hidden in one function?
4. Why is a deterministic fake assistant useful for tests?
5. Who should enforce the source boundary: the app or the model?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: replaceable implementation, test fake, provider independence
END

QUESTION 2
BEGIN
  CONSIDER: validation, evaluation, user trust, source grounding
END

QUESTION 3
BEGIN
  WATCH: hard to test, hard to replace, hidden policy
END

QUESTION 4
BEGIN
  USE: stable outputs, regression checks, no credentials
END

QUESTION 5
BEGIN
  ANSWER: application policy first, model assistance second
END
```

## 🔗 Resources

- [Official Python documentation: typing.Protocol](https://docs.python.org/3.14/library/typing.html#typing.Protocol)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [OpenAI documentation: Structured model outputs](https://platform.openai.com/docs/guides/structured-outputs)
- [OpenAI documentation: Retrieval](https://platform.openai.com/docs/guides/retrieval)

## 🧭 Takeaways

- AI apps are workflows with clear boundaries, not a single model call.
- Structured responses make validation and evaluation possible.
- Replaceable components make portfolio projects more professional.
