# Persistent Task Dashboard Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a database-backed local web dashboard.
- Combine migrations, repositories, filtering, pagination, rendering, and tests.
- Build a persistent task dashboard with SQLite.
- Explain which production concerns remain intentionally out of scope.

## 🧠 Layman Explanation

The capstone is a task board that remembers work after the program stops. Instead of writing everything to JSON, the app stores projects and tasks in SQLite, gives route handlers a repository to call, and proves important behavior with tests.

> Key mental model: the dashboard is a web app, but its trustworthiness comes from clean storage boundaries.

## 🌍 Why This Matters

Task dashboards are common in real work: issue trackers, support queues, CRM reminders, onboarding checklists, and internal operations tools all follow similar patterns. A portfolio version does not need enterprise features, but it should show professional instincts: migrations, safe queries, validation, tests, and clear separation between web and storage code.

This is still a local learning app. It does not include real authentication, CSRF protection, multi-user authorization, deployment, connection pooling, database backups, or a production database server. Those arrive in later Web Development months.

## 📚 Capstone Requirements

| Feature | Minimum Behavior | Quality Expectation |
|---|---|---|
| Startup | Runs migrations before serving routes | Fails visibly if schema setup fails. |
| Projects | Stores project names | Uses unique names and stable IDs. |
| Tasks | Stores title, status, project, creation time, optional due date | Validates before insert. |
| Dashboard | Lists tasks with status and project | Escapes user-controlled text. |
| Filtering | Filters by status and search text | Uses allowlists and placeholders. |
| Pagination | Shows limited task pages | Clamps page size. |
| Repository | Owns all SQL | Returns dataclasses or simple values. |
| Tests | Covers migrations, repository, handlers, validation, and filtering | Uses temporary databases. |

## 💻 Project Skeleton

Use the existing simple web-app style from earlier months, but move database work behind a dedicated repository module.

```text
task_dashboard/
  app.py
  database.py
  filters.py
  models.py
  rendering.py
  repository.py
  routing.py
  server.py
  tests/
    test_database.py
    test_filters.py
    test_repository.py
    test_routes.py
    test_rendering.py
```

## 💻 Code Example

This sketch shows how startup and a list route can cooperate without putting SQL in the route. It is intentionally partial so you still design the full capstone.

```python
from dataclasses import dataclass
from html import escape
from http import HTTPStatus
from pathlib import Path


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    content_type: str
    body: str


@dataclass(frozen=True)
class TaskSummary:
    id: int
    title: str
    status: str
    project_name: str


@dataclass(frozen=True)
class TaskFilters:
    status: str | None
    search: str
    page: int
    page_size: int


class TaskRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def list_tasks(self, filters: TaskFilters) -> list[TaskSummary]:
        raise NotImplementedError("Use sqlite3, placeholders, LIMIT, and OFFSET.")


def render_dashboard(tasks: list[TaskSummary]) -> str:
    rows = []
    for task in tasks:
        rows.append(
            "<tr>"
            f"<td>{task.id}</td>"
            f"<td>{escape(task.title)}</td>"
            f"<td>{escape(task.status)}</td>"
            f"<td>{escape(task.project_name)}</td>"
            "</tr>"
        )
    return "<h1>Task Dashboard</h1><table>" + "".join(rows) + "</table>"


def list_tasks_handler(
    filters: TaskFilters,
    repository: TaskRepository,
) -> Response:
    tasks = repository.list_tasks(filters)
    return Response(
        status=HTTPStatus.OK,
        content_type="text/html; charset=utf-8",
        body=render_dashboard(tasks),
    )
```

The real project should implement the repository, migration runner, filter parser, create-task route, update-status route, and tests.

## ⚠️ Common Mistakes

- Starting with HTML polish before storage behavior is correct.
- Letting route handlers build SQL strings.
- Forgetting to escape task titles and project names.
- Treating migration setup as a manual instruction instead of app startup behavior.
- Testing only the happy path.
- Ignoring pagination until the dashboard is already slow.
- Calling this production-ready before authentication, CSRF, deployment, backups, and permissions exist.

## 💡 Reminder

A good capstone proves judgment: small features, strong boundaries, and tests for the risky paths.

## 🧼 Clean-Code Lens

- Keep `database.py` responsible for migrations and connection helpers.
- Keep `repository.py` responsible for SQL.
- Keep `filters.py` responsible for parsing query parameters.
- Keep `rendering.py` responsible for HTML escaping.
- Keep route handlers short enough that each can be tested directly.
- Keep generated sample data fake and non-sensitive.

## 🧪 Practice Tasks

1. Implement migrations for `projects`, `tasks`, and `schema_migrations`.
2. Implement repository methods for creating projects, creating tasks, listing tasks, and changing status.
3. Add filter parsing for `status`, `search`, `page`, and `page_size`.
4. Render dashboard rows safely with escaped values.
5. Write tests for valid creation, invalid creation, filtering, pagination clamping, and escaped rendering.
6. Add a short README section explaining what the app does not yet include.

## ✅ Knowledge Check

1. Why should migrations run before the server starts accepting requests?
2. Which module should own SQL statements in this capstone?
3. What makes a task title unsafe to render directly?
4. Why should filter parsing happen before repository access?
5. Name four production concerns intentionally postponed by this local capstone.

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: known schema, fail fast, avoid runtime surprises
END

QUESTION 2
BEGIN
  ANSWER_WITH: repository.py or repository layer
END

QUESTION 3
BEGIN
  WATCH: user input, HTML injection, escaping
END

QUESTION 4
BEGIN
  ORDER: query string, validation, allowlists, safe SQL parameters
END

QUESTION 5
BEGIN
  EXAMPLES: authentication, CSRF, authorization, deployment, backups, pooling
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `html` documentation](https://docs.python.org/3.14/library/html.html)
- [Python 3.14 `http.server` documentation](https://docs.python.org/3.14/library/http.server.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

## 🧭 Takeaways

- A persistent dashboard needs storage design, not only routes and templates.
- Repositories keep database decisions reviewable.
- Migrations turn database changes into repeatable code.
- Safe filtering, pagination, and escaping are part of normal web development.
- A portfolio capstone should be honest about what is and is not production-ready.
