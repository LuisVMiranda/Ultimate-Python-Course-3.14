# Domain Model, Data, and Migrations

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small domain model for a backend capstone.
- Store records with clear validation and database constraints.
- Explain why migrations protect data over time.
- Use repository functions to keep SQL out of business logic.
- Identify privacy and integrity risks in stored data.

## 🧠 Layman Explanation

Your database is the app's notebook of record. If the notebook has unlabeled pages, crossed-out rules, and no history of changes, nobody can trust it for serious work.

> Key mental model: data design is where business rules become durable.

A capstone does not need a huge schema. It needs a small schema that says what must be true: required fields, valid statuses, timestamps, ownership, and relationships.

## 🌍 Why This Matters

Most backend jobs involve changing data safely. Developers add fields, migrate old records, protect private information, and write queries that do not accidentally leak or corrupt records.

For a portfolio project, a clean schema plus migration notes show that you are thinking beyond "it works on my machine."

## 📚 Concept Walkthrough

| Data Concern | Meaning | Capstone Habit |
|---|---|---|
| Entity | A thing the app tracks | `Application`, `Issue`, `ClientRequest` |
| Invariant | A rule that should always be true | Status must be one of the allowed values |
| Constraint | A database-level rule | `NOT NULL`, `CHECK`, `UNIQUE` |
| Migration | A planned schema change | Add a column without losing data |
| Repository | A function that owns data access | `create_application`, `list_applications` |
| Ownership | Which user may access a record | Query by record id and owner id together |

Start with the smallest useful schema. Add more tables only when a workflow needs them.

## 💻 Code Example

This example keeps a job-application record small and validates it before storage.

```python
from dataclasses import dataclass
from datetime import date
import sqlite3


VALID_STATUSES = {"draft", "applied", "interviewing", "offer", "closed"}


@dataclass(frozen=True)
class JobApplication:
    company: str
    role: str
    status: str
    follow_up_on: date | None


def validate_application(application: JobApplication) -> None:
    if not application.company.strip():
        raise ValueError("Company is required.")
    if not application.role.strip():
        raise ValueError("Role is required.")
    if application.status not in VALID_STATUSES:
        raise ValueError("Status is not allowed.")


def create_schema(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS job_applications (
            id INTEGER PRIMARY KEY,
            owner_id TEXT NOT NULL,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL CHECK (
                status IN ('draft', 'applied', 'interviewing', 'offer', 'closed')
            ),
            follow_up_on TEXT
        )
        """
    )
    connection.commit()


def save_application(
    connection: sqlite3.Connection,
    owner_id: str,
    application: JobApplication,
) -> int:
    validate_application(application)
    cursor = connection.execute(
        """
        INSERT INTO job_applications
            (owner_id, company, role, status, follow_up_on)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            owner_id,
            application.company.strip(),
            application.role.strip(),
            application.status,
            application.follow_up_on.isoformat() if application.follow_up_on else None,
        ),
    )
    connection.commit()
    return int(cursor.lastrowid)


def list_applications(connection: sqlite3.Connection, owner_id: str) -> list[tuple[str, str, str]]:
    rows = connection.execute(
        """
        SELECT company, role, status
        FROM job_applications
        WHERE owner_id = ?
        ORDER BY company, role
        """,
        (owner_id,),
    ).fetchall()
    return [(str(company), str(role), str(status)) for company, role, status in rows]
```

Notice that ownership appears in both insert and list operations. That is not optional decoration. It is part of the privacy model.

## ⚠️ Common Mistakes

- Letting the database accept statuses the app cannot understand.
- Storing private notes without deciding who can read them.
- Writing SQL directly inside HTTP handlers.
- Changing schemas manually without a migration note.
- Using string formatting to build SQL values.
- Forgetting to test empty strings, invalid statuses, and ownership boundaries.

## 💡 Reminder

Validation belongs in Python, but durable rules should also be backed by database constraints when possible.

## 🧼 Clean-Code Lens

- Keep domain objects small and boring.
- Use constants for allowlisted values.
- Parameterize SQL values.
- Query by owner and record id together when records are private.
- Keep migrations numbered and reversible in intent, even if the beginner version is manual.
- Avoid storing secrets or credentials in the application database unless the lesson explicitly teaches secret storage.

## 🧪 Practice Tasks

1. Define the main entity for your capstone.
2. List five fields and mark which are required.
3. Choose one status field and write its allowed values.
4. Draft a `CREATE TABLE` statement with at least two constraints.
5. Write one repository function for creating a record and one for listing records by owner.
6. Write a migration note for one future field you may add later.

## ✅ Knowledge Check

1. Why should a domain rule sometimes appear in both Python validation and the database?
2. What problem does a migration solve?
3. Why should private records usually be queried by owner id?
4. Why is string formatting dangerous for SQL values?
5. What makes a repository function useful?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: fast feedback plus durable data protection
  CONSIDER: schema change history, data preservation, deployment order
  CONSIDER: privacy, authorization, record isolation
  CONSIDER: SQL injection, parameterized values
  WATCH: separates storage from HTTP and service logic
END
```

## 🔗 Resources

- [Official Python documentation: sqlite3](https://docs.python.org/3.14/library/sqlite3.html)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: datetime](https://docs.python.org/3.14/library/datetime.html)
- [SQLite documentation: CREATE TABLE](https://www.sqlite.org/lang_createtable.html)

## 🧭 Takeaways

- A small schema with real constraints is better than a large vague schema.
- Repository functions make data behavior easier to test and review.
- Privacy and integrity belong in the data design from the start.
