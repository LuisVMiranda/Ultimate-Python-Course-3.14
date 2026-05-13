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
