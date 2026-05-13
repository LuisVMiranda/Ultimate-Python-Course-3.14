from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TagReview:
    tag: str
    approved: bool


def normalize_tag(tag: str) -> str:
    cleaned = tag.strip().lower().replace(" ", "-")
    if not cleaned:
        raise ValueError("tag must not be blank")
    return cleaned


def build_approved_lookup(approved_tags: list[str]) -> set[str]:
    return {normalize_tag(tag) for tag in approved_tags}


def review_tags(incoming_tags: list[str], approved_tags: list[str]) -> list[TagReview]:
    approved_lookup = build_approved_lookup(approved_tags)
    reviews: list[TagReview] = []
    for tag in incoming_tags:
        normalized = normalize_tag(tag)
        reviews.append(TagReview(tag=normalized, approved=normalized in approved_lookup))
    return reviews


def main() -> None:
    approved = ["billing", "account-access", "bug-report", "feature-request"]
    incoming = [" Billing ", "Security Question", "bug report", "feature-request"]
    for review in review_tags(incoming, approved):
        status = "approved" if review.approved else "needs review"
        print(f"{review.tag}: {status}")


if __name__ == "__main__":
    main()
