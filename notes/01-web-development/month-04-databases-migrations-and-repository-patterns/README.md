# Month 04: Databases, Migrations, And Repository Patterns

## 🎯 Month Goal

By the end of this month, you will be able to replace local JSON files with a small SQLite database, evolve the schema safely, keep SQL behind a repository boundary, test database-backed routes, and build a persistent task dashboard. The goal is not to memorize SQL tricks. The goal is to learn how web applications keep state without turning storage into scattered, fragile code.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Relational data and SQLite | Create tables, insert rows, query rows, and commit changes intentionally. |
| 2 | Schema design and migrations | Design task tables and evolve them with repeatable migrations. |
| 3 | Repository patterns and queries | Hide SQL behind small Python functions or classes. |
| 4 | Route integration and tests | Build and test a persistent task dashboard capstone. |

## Lessons

1. `01-relational-data-and-sqlite-for-web-apps.md`
2. `02-schema-design-constraints-and-migrations.md`
3. `03-repository-patterns-and-connection-boundaries.md`
4. `04-safe-queries-filtering-and-pagination.md`
5. `05-testing-database-backed-routes.md`
6. `06-persistent-task-dashboard-capstone.md`

## Capstone

Build a local persistent task dashboard that stores projects and tasks in SQLite. The app should list tasks, create tasks, filter by status, paginate long lists, and run migrations before serving requests.

Professional boundaries matter more than visual complexity:

- route handlers validate request data before calling the repository;
- SQL uses placeholders, never string formatting with user input;
- schema changes are recorded as migrations;
- database connections are opened, committed, rolled back, and closed deliberately;
- tests use temporary databases, not a learner's real practice file.

## Quality Gates

- Learner can explain why a database is different from a JSON file.
- Learner can create a small normalized schema with constraints.
- Learner can run idempotent migrations and track schema versions.
- Learner can write repository functions that keep SQL out of route handlers.
- Learner can test database-backed workflows with isolated temporary databases.
