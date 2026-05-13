# 03 - Linear Search and Membership Tradeoffs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why list membership can require a scan.
- Use a `set` for repeated membership checks.
- Describe the setup cost of building a better lookup structure.
- Choose a collection based on the operation you perform most.

## 🧠 Layman Explanation

A list is like a line of people. To find one person, you may need to walk down the line. A set is more like a check-in desk with a fast lookup system. You spend time preparing the system, but repeated checks become easier.

Neither structure is "always better." The right choice depends on what you need to do.

> Mental model: choose the collection that makes your common operation simple, safe, and predictable.

## 🌍 Why This Matters

Membership checks appear in web permissions, fraud rules, duplicate detection, import validation, log filtering, data cleaning, and test selection. A beginner often writes `item in some_list` everywhere because it is readable. That can be fine once, but repeated checks against a large list may become avoidable work.

Professional performance starts with matching the data structure to the job.

## 📚 Concept Walkthrough

| Task | Good Candidate | Why |
|---|---|---|
| Preserve original order and duplicates | `list` | Keeps sequence exactly as received |
| Repeated membership checks | `set` | Designed for fast membership testing |
| Associate keys with values | `dict` | Stores lookup key and related data |
| Need both order and membership | `list` plus `set` | Keep display order and fast validation |

## 💻 Code Example

This example checks whether incoming fictional support tags are approved. It keeps the original list for display and builds a set for repeated checks.

```python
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
```

The lookup set is built once. Each repeated membership check then uses the structure designed for that job.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Rebuilding the set inside the loop | Repeats setup cost unnecessarily | Build the lookup once |
| Replacing every list with a set | Loses ordering and duplicates | Preserve list when sequence matters |
| Skipping normalization | Same tag appears in multiple spellings | Normalize at the boundary |
| Using real customer tags in examples | Can expose private workflow details | Use fictional labels |

## 💡 Reminder

If you check membership many times, consider whether a lookup structure should be built once before the loop.

## 🧼 Clean-Code Lens

- Normalize data before lookup.
- Keep validation and review logic in separate functions.
- Use immutable result objects when the result should not change.
- Preserve original ordering when humans need to inspect output.
- Avoid hidden global sets that make tests order-dependent.

## 🧪 Practice Tasks

1. Add `"refund"` to the approved tags and test several spellings.
2. Modify `normalize_tag()` to reject tags longer than 40 characters.
3. Explain when a plain list would still be the better structure.
4. Write a short note comparing setup cost and repeated lookup cost.

## ✅ Knowledge Check

1. Why can list membership be linear?
2. Why does a set help with repeated membership checks?
3. What setup cost does the example pay before the loop?
4. Why is normalization part of correctness, not just style?
5. Why should order-sensitive output avoid set-only storage?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: approved lookup, length validation, order requirements, setup once
  WATCH: do not remove sequence information unless it is truly unnecessary
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: scan, hash lookup, build set, consistent keys, human-readable order
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: Set Types](https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset)
- [Python 3.14 Standard Library: Mapping Types](https://docs.python.org/3.14/library/stdtypes.html#mapping-types-dict)
- [Python 3.14 Tutorial: Sets](https://docs.python.org/3.14/tutorial/datastructures.html#sets)

## 🧭 Takeaways

- List membership can scan through items.
- Sets are useful for repeated membership checks.
- Building a lookup structure has a setup cost.
- Correct normalization protects both correctness and performance.
- The best collection depends on the operation and output requirements.

