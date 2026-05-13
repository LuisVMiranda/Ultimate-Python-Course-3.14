# Capstone Test Plan and Quality Gates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a test plan for a small backend capstone.
- Cover happy paths, edge cases, validation, storage, and security boundaries.
- Use quality gates to decide whether the project is ready to present.
- Write tests that call service functions directly.
- Explain which checks remain manual or production-only.

## 🧠 Layman Explanation

A test plan is a preflight checklist. It does not guarantee every possible flight will be perfect, but it catches the predictable failures before takeoff.

> Key mental model: quality gates turn "I think it works" into "I checked these specific behaviors."

The capstone should include enough tests to prove the important behavior, not random tests written only to increase a number.

## 🌍 Why This Matters

Backend developers are trusted when they can change systems without breaking important workflows. Tests protect validation, data access, permissions, error responses, and release behavior.

For a portfolio, a clear test plan shows the learner understands risk. It also gives reviewers a fast way to inspect engineering habits.

## 📚 Concept Walkthrough

| Test Category | What It Proves | Example |
|---|---|---|
| Unit test | One function follows its contract | Empty title is rejected |
| Service test | A workflow behaves correctly | Create task returns stored task |
| Repository test | Data access is safe | User cannot list another user's records |
| API contract test | HTTP response shape is stable | Validation returns `400` and error code |
| Regression test | A fixed bug stays fixed | Tampered session is rejected |
| Smoke test | App can start and answer basic route | `/health` returns `200` |

Quality gates should be concrete:

| Gate | Pass Condition |
|---|---|
| Tests | All local tests pass |
| Code examples | Important snippets run or parse |
| Security | Private data is not logged or returned in errors |
| Data | Migrations and constraints are documented |
| Docs | README explains setup, verification, and limits |

## 💻 Code Example

This example tests a service boundary without an HTTP server.

```python
import unittest


class ValidationError(Exception):
    pass


def create_issue(title: str, owner_id: str) -> dict[str, str]:
    clean_title = title.strip()
    clean_owner = owner_id.strip()

    if not clean_title:
        raise ValidationError("Title is required.")
    if not clean_owner:
        raise ValidationError("Owner is required.")

    return {"title": clean_title, "owner_id": clean_owner, "status": "open"}


class CreateIssueTests(unittest.TestCase):
    def test_creates_open_issue_with_trimmed_title(self) -> None:
        issue = create_issue("  Fix dashboard filter  ", "user-123")

        self.assertEqual(issue["title"], "Fix dashboard filter")
        self.assertEqual(issue["owner_id"], "user-123")
        self.assertEqual(issue["status"], "open")

    def test_rejects_blank_title(self) -> None:
        with self.assertRaises(ValidationError):
            create_issue("   ", "user-123")

    def test_rejects_blank_owner(self) -> None:
        with self.assertRaises(ValidationError):
            create_issue("Fix dashboard filter", " ")


if __name__ == "__main__":
    unittest.main()
```

These tests are small because the function is small. That is the design lesson.

## ⚠️ Common Mistakes

- Testing only happy paths.
- Testing implementation details instead of behavior.
- Skipping ownership and privacy tests.
- Letting API error shapes change accidentally.
- Writing tests that require real external services.
- Treating manual clicking as enough evidence.

## 💡 Reminder

Every important risk should have either an automated test, a manual check, or a documented reason it is out of scope.

## 🧼 Clean-Code Lens

- Keep service functions easy to call from tests.
- Use temporary databases for repository tests.
- Prefer fake mailers, fake clocks, and fake external clients.
- Give tests behavior-focused names.
- Keep quality gates in the README or release checklist.
- Do not hide failing tests to make a portfolio look cleaner.

## 🧪 Practice Tasks

1. Write a test plan table for your capstone.
2. Add three service tests for validation and normal workflow behavior.
3. Add one repository test for ownership or filtering.
4. Add one API contract test for a validation error.
5. Add one regression test for a security or data bug.
6. Write a release quality gate checklist and mark each item pass, fail, or deferred.

## ✅ Knowledge Check

1. What is the difference between a test category and a quality gate?
2. Why should service functions be testable without an HTTP server?
3. Which capstone risks usually deserve regression tests?
4. Why are fake external clients useful in tests?
5. What should happen when a quality gate fails?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: type of evidence versus release decision
  CONSIDER: speed, isolation, simpler debugging
  CONSIDER: validation, privacy, auth, SQL, sessions, error shape
  CONSIDER: deterministic tests, no network dependency, safety
  WATCH: fix, defer with reason, or do not present as ready
END
```

## 🔗 Resources

- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python documentation: tempfile](https://docs.python.org/3.14/library/tempfile.html)
- [Official Python documentation: sqlite3](https://docs.python.org/3.14/library/sqlite3.html)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

## 🧭 Takeaways

- Tests should match the capstone's real risks.
- Quality gates make readiness visible.
- A professional project explains deferred checks instead of hiding them.
