# Safe Queries, Filtering, And Pagination

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build filtered SQL queries without injecting user input into SQL text.
- Validate filter and pagination parameters from query strings.
- Use `LIMIT` and `OFFSET` for small dashboard pages.
- Explain when pagination becomes a performance and product concern.

## 🧠 Layman Explanation

Filtering a dashboard is like asking a librarian for "only the books on this shelf." Pagination is asking for "the next 20, not the entire library." The request can be useful, but the librarian still needs rules so the request does not become impossible, expensive, or unsafe.

> Key mental model: user-controlled filters choose allowed options; they should not write SQL.

## 🌍 Why This Matters

Dashboards can grow from ten rows to thousands. A task page that fetches everything may feel fine on day one and become slow later. Filters and pagination make pages usable, but they also introduce risk: invalid statuses, oversized page sizes, negative offsets, and SQL injection if query strings are pasted directly into SQL.

Professional backend code treats query parameters as untrusted input, even when they come from a simple local form.

## 📚 Concept Walkthrough

| Concern | Good Habit | Example |
|---|---|---|
| Status filter | Allowlist known values | `todo`, `doing`, `done` |
| Sort order | Map names to trusted SQL snippets | `created_desc` becomes `created_at DESC` |
| Page size | Clamp to a maximum | `min(requested, 50)` |
| Offset | Derive from validated page number | `(page - 1) * page_size` |
| Search text | Use placeholders | `WHERE title LIKE ?` |

## 💻 Code Example

Column names and directions cannot be placeholders in most SQL APIs, so map user choices to trusted SQL fragments. Values still use placeholders.

```python
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
import sqlite3


ALLOWED_STATUSES = {"todo", "doing", "done"}
SORT_OPTIONS = {
    "newest": "created_at DESC, id DESC",
    "oldest": "created_at ASC, id ASC",
    "title": "title COLLATE NOCASE ASC, id ASC",
}


@dataclass(frozen=True)
class TaskFilters:
    status: str | None
    search: str
    sort: str
    page: int
    page_size: int


def parse_filters(query: dict[str, list[str]]) -> TaskFilters:
    status = first_value(query, "status").strip()
    search = first_value(query, "search").strip()
    sort = first_value(query, "sort").strip() or "newest"
    page = parse_positive_int(first_value(query, "page"), default=1, maximum=10_000)
    page_size = parse_positive_int(first_value(query, "page_size"), default=20, maximum=50)

    if status and status not in ALLOWED_STATUSES:
        status = ""
    if sort not in SORT_OPTIONS:
        sort = "newest"

    return TaskFilters(
        status=status or None,
        search=search[:80],
        sort=sort,
        page=page,
        page_size=page_size,
    )


def first_value(query: dict[str, list[str]], name: str) -> str:
    values = query.get(name, [])
    return values[0] if values else ""


def parse_positive_int(raw_value: str, *, default: int, maximum: int) -> int:
    try:
        value = int(raw_value)
    except ValueError:
        return default
    if value < 1:
        return default
    return min(value, maximum)


def list_tasks(database_path: Path, filters: TaskFilters) -> list[tuple[int, str, str]]:
    clauses: list[str] = []
    parameters: list[object] = []

    if filters.status:
        clauses.append("status = ?")
        parameters.append(filters.status)
    if filters.search:
        clauses.append("title LIKE ?")
        parameters.append(f"%{filters.search}%")

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_sql = SORT_OPTIONS[filters.sort]
    offset = (filters.page - 1) * filters.page_size

    sql = f"""
        SELECT id, title, status
        FROM tasks
        {where_sql}
        ORDER BY {order_sql}
        LIMIT ? OFFSET ?
    """
    parameters.extend([filters.page_size, offset])

    with closing(sqlite3.connect(database_path)) as connection:
        rows = connection.execute(sql, parameters).fetchall()
    return [(int(row[0]), str(row[1]), str(row[2])) for row in rows]
```

The `where_sql` and `order_sql` strings are built from internal code, not raw user text. User values go into `parameters`.

## ⚠️ Common Mistakes

- Putting query-string values directly into `ORDER BY`.
- Accepting unlimited `page_size` values.
- Treating invalid filters as database errors instead of validation cases.
- Fetching every task and filtering in Python after the table grows.
- Forgetting stable secondary sort fields, which can make pages jump.
- Hiding empty results without telling the user which filters are active.

## 💡 Reminder

Placeholders protect values, but trusted allowlists protect SQL structure such as column names and sort directions.

## 🧼 Clean-Code Lens

- Parse filters into a dataclass before calling the repository.
- Keep maximum page sizes small and explicit.
- Use stable ordering for paginated results.
- Keep query-building branches simple and easy to inspect.
- Add tests for invalid filters, huge page sizes, and search text containing quotes.

## 🧪 Practice Tasks

1. Add a `priority` filter with an allowlist of `low`, `normal`, and `high`.
2. Add a test case for `page_size=9999`.
3. Explain why `sort` is mapped through `SORT_OPTIONS`.
4. Add a filter summary string for the rendered dashboard.
5. Compare offset pagination with a "load more after id" approach in plain language.

## ✅ Knowledge Check

1. Why can user values use placeholders but column names need allowlists?
2. What problem does pagination solve?
3. Why should page size have a maximum?
4. What does stable ordering prevent?
5. Where should query-string parsing happen before repository access?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: SQL values, SQL syntax, trusted mapping
END

QUESTION 2
BEGIN
  USE: smaller pages, faster responses, readable dashboard
END

QUESTION 3
BEGIN
  WATCH: expensive requests, memory, denial of service
END

QUESTION 4
BEGIN
  CONSIDER: duplicate timestamps, consistent next page, no skipped rows
END

QUESTION 5
BEGIN
  ORDER: parse request, validate filters, call repository
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` placeholders guide](https://docs.python.org/3.14/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries)
- [Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [SQLite `SELECT` documentation](https://www.sqlite.org/lang_select.html)

## 🧭 Takeaways

- Filters and pagination are normal dashboard features and normal security boundaries.
- SQL values should use placeholders.
- SQL structure should come from trusted internal mappings.
- Small validation choices prevent slow, confusing, and unsafe pages.
