from dataclasses import dataclass


VALID_TYPES = {"blocker", "suggestion", "question", "praise"}


@dataclass(frozen=True)
class ReviewComment:
    comment_type: str
    location: str
    evidence: str
    risk_or_reason: str
    next_action: str


def format_comment(comment: ReviewComment) -> str:
    if comment.comment_type not in VALID_TYPES:
        raise ValueError(f"Unsupported comment type: {comment.comment_type}")
    return (
        f"[{comment.comment_type.upper()}] {comment.location}\n"
        f"Evidence: {comment.evidence}\n"
        f"Why it matters: {comment.risk_or_reason}\n"
        f"Next action: {comment.next_action}"
    )


comment = ReviewComment(
    comment_type="blocker",
    location="sample-data.json",
    evidence="The example contains a real-looking email address.",
    risk_or_reason="Public portfolio samples should use fictional personal data.",
    next_action="Replace it with a clearly fictional address before publishing.",
)

print(format_comment(comment))
