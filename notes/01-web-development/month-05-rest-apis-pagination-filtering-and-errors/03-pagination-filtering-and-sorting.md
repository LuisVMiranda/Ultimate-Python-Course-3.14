# Pagination, Filtering, and Sorting

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why APIs should avoid returning unlimited lists.
- Parse and validate `limit`, `offset`, `tag`, and `sort` query parameters.
- Return pagination metadata that helps clients request the next page.
- Keep filtering allowlisted instead of exposing arbitrary fields.
- Identify performance and privacy risks in list endpoints.

## 🧠 Layman Explanation

Pagination is like giving someone one page of a notebook at a time instead of dropping the whole notebook on the desk. Filtering is like saying "only show me notes tagged career." Sorting is like deciding whether the newest notes or oldest notes appear first.

> Key mental model: list endpoints need boundaries because data grows faster than demos do.

Without limits, a list endpoint can become slow, expensive, and unstable. Even a small API should teach the habit of controlling how much data a client can request.

## 🌍 Why This Matters

Production APIs often serve many clients at once. An endpoint that returns every row can waste memory, lock databases longer than needed, and leak more data than the client actually needs. Good pagination is both a performance practice and a safety practice.

Filtering and sorting also need care. If an API blindly trusts field names from the query string, it may expose private fields, create inefficient queries, or allow confusing behavior that clients start depending on.

## 📚 Concept Walkthrough

| Query Parameter | Purpose | Safe Habit |
|---|---|---|
| `limit` | Maximum items returned | Clamp to a small allowed range |
| `offset` | Number of items to skip | Require zero or positive values |
| `tag` | Filter by category | Normalize and compare allowlisted fields |
| `sort` | Order the results | Allow only known sort options |

| Response Field | Meaning |
|---|---|
| `data` | Current page of items |
| `meta.limit` | Limit actually used |
| `meta.offset` | Offset actually used |
| `meta.count` | Items returned on this page |
| `meta.total` | Total items after filtering |
| `links.next` | URL for the next page, if one exists |

## 💻 Code Example

```python
from dataclasses import dataclass
from urllib.parse import urlencode


@dataclass(frozen=True)
class Note:
    id: int
    title: str
    tag: str
    is_public: bool


def parse_int(value: str | None, default: int, minimum: int, maximum: int) -> int:
    if value is None or value.strip() == "":
        return default
    try:
        number = int(value)
    except ValueError:
        return default
    return max(minimum, min(number, maximum))


def first_value(query: dict[str, list[str]], name: str) -> str | None:
    values = query.get(name, [])
    if not values:
        return None
    return values[0]


def serialize_note(note: Note) -> dict[str, object]:
    return {"id": note.id, "title": note.title, "tag": note.tag}


def list_public_notes(
    notes: list[Note],
    query: dict[str, list[str]],
) -> dict[str, object]:
    limit = parse_int(first_value(query, "limit"), default=10, minimum=1, maximum=50)
    offset = parse_int(first_value(query, "offset"), default=0, minimum=0, maximum=10_000)
    tag = (first_value(query, "tag") or "").strip().lower()
    sort = (first_value(query, "sort") or "newest").strip().lower()

    visible = [note for note in notes if note.is_public]
    if tag:
        visible = [note for note in visible if note.tag.lower() == tag]

    if sort == "oldest":
        visible = sorted(visible, key=lambda note: note.id)
    else:
        visible = sorted(visible, key=lambda note: note.id, reverse=True)

    page = visible[offset : offset + limit]
    next_offset = offset + limit
    next_link = None
    if next_offset < len(visible):
        next_link = "/notes?" + urlencode(
            {"limit": limit, "offset": next_offset, "tag": tag, "sort": sort}
        )

    return {
        "data": [serialize_note(note) for note in page],
        "meta": {
            "limit": limit,
            "offset": offset,
            "count": len(page),
            "total": len(visible),
        },
        "links": {"next": next_link},
    }
```

The example defaults invalid integers instead of crashing. A later lesson will show how to return structured validation errors when strict behavior is better.

## ⚠️ Common Mistakes

- Letting clients request unlimited result sizes.
- Sorting by any raw field name supplied in the URL.
- Filtering after serialization and accidentally including private items first.
- Returning a page of data without metadata.
- Treating invalid query parameters inconsistently across endpoints.

## 💡 Reminder

Every list endpoint should answer: how much data, from where, filtered how, and ordered how?

## 🧼 Clean-Code Lens

- Keep parsing helpers small and reusable.
- Clamp `limit` even when the client asks for more.
- Filter private records before slicing the page.
- Use allowlisted sort names such as `newest` and `oldest`.
- Return pagination metadata so clients do not scrape behavior from guesses.

## 🧪 Practice Tasks

1. Add a `q` search filter that matches note titles case-insensitively.
2. Add a `links.previous` value when `offset` is greater than zero.
3. Change invalid `limit` behavior from defaulting to returning an error design.
4. Write a table of allowed sort options for a bookmarks API.
5. Explain why filtering private records after pagination can create confusing pages.

## ✅ Knowledge Check

1. Why is an unlimited list endpoint dangerous?
2. Why should `limit` have a maximum value?
3. What is the purpose of `meta.total`?
4. Why should sorting fields be allowlisted?
5. What can go wrong if private records are filtered after slicing the page?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: query parsing, clamp, allowlist, metadata, private-before-page
  WATCH: unlimited results, raw field names, inconsistent invalid input
END

KNOWLEDGE CHECK
BEGIN
  CONSIDER: performance, memory, client navigation, data exposure, stable contract
END
```

## 🔗 Resources

- [Official Python `urllib.parse.urlencode` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official Python sequence operations documentation](https://docs.python.org/3.14/library/stdtypes.html#sequence-types-list-tuple-range)
- [MDN URL search parameters](https://developer.mozilla.org/en-US/docs/Web/API/URLSearchParams)

## 🧭 Takeaways

- Pagination protects performance and reliability.
- Filtering and sorting are part of the public API contract.
- Query parameters are user input and must be validated.
- List responses should include metadata, not only raw arrays.
