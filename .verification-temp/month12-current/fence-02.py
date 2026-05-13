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
