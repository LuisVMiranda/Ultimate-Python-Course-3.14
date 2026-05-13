# Security Regression Tests and Review Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain security regression tests in plain language.
- Write tests for XSS escaping, redirect validation, SQL boundaries, and session tampering.
- Use attack-shaped examples safely in local tests.
- Document review evidence for a portfolio or release checklist.
- Distinguish automated proof from remaining manual review.

## 🧠 Layman Explanation

A security regression test is a smoke alarm for a bug you never want to reintroduce. Once you discover that a route must reject tampered cookies or escape a note title, you write a test so the app complains if someone breaks that behavior later.

> Key mental model: a security fix without a regression test can quietly disappear.

Tests do not replace judgment, but they make important rules executable.

## 🌍 Why This Matters

Security work often fails during maintenance. A future developer changes a template, adds a sort option, rewrites a login helper, or "cleans up" an error path and accidentally removes a hardening rule.

Professional teams keep evidence: tests, checklists, review notes, dependency scans, configuration checks, and deployment records. Beginners can start with focused unit tests and honest documentation.

## 📚 Concept Walkthrough

| Test Target | Example Assertion |
|---|---|
| Output encoding | Rendered page contains escaped text, not raw `<script>` |
| Redirect validation | External `next=` URL falls back to `/` |
| SQL value handling | Search text with quotes returns normal results or no results |
| SQL structure allowlist | Unknown sort falls back to a safe column |
| Session integrity | Tampered token returns unauthenticated behavior |
| Authorization | User cannot read another user's record |

Use harmless strings that look like attacks. The point is to prove your code treats them as data.

## 💻 Code Example

This test file uses simple functions so the security contracts are easy to see.

```python
from html import escape
from urllib.parse import urlparse
import hmac
import unittest


def render_title(title: str) -> str:
    return f"<h1>{escape(title, quote=True)}</h1>"


def local_redirect_target(target: str) -> str:
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc or not target.startswith("/") or target.startswith("//"):
        return "/"
    return target


def sort_column(requested: str) -> str:
    allowed = {"created": "created_at", "title": "title"}
    return allowed.get(requested, "created_at")


def valid_signature(signature: str, expected: str) -> bool:
    return hmac.compare_digest(signature, expected)


class SecurityRegressionTests(unittest.TestCase):
    def test_title_is_escaped_before_rendering(self) -> None:
        page = render_title("<script>alert('x')</script>")
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_external_redirect_falls_back_to_home(self) -> None:
        self.assertEqual(local_redirect_target("https://example.invalid"), "/")
        self.assertEqual(local_redirect_target("//example.invalid"), "/")
        self.assertEqual(local_redirect_target("/dashboard"), "/dashboard")

    def test_unknown_sort_uses_safe_default(self) -> None:
        self.assertEqual(sort_column("title"), "title")
        self.assertEqual(sort_column("title; DROP TABLE notes"), "created_at")

    def test_signature_check_uses_exact_expected_value(self) -> None:
        self.assertTrue(valid_signature("abc123", "abc123"))
        self.assertFalse(valid_signature("abc123x", "abc123"))


if __name__ == "__main__":
    unittest.main()
```

The tests are small because each one protects one rule. A full capstone should also test route-level behavior, database helpers, and private-resource access.

## ⚠️ Common Mistakes

- Testing only normal inputs after fixing a security bug.
- Writing one giant "security test" that fails without explaining the broken rule.
- Using real secrets, tokens, or production URLs in tests.
- Treating a passing unit test suite as a complete security audit.
- Forgetting to test negative cases like tampered cookies and unauthorized ids.
- Keeping review evidence only in memory instead of a repository file.

## 💡 Reminder

Security tests should make dangerous behavior boringly repeatable to check.

## 🧼 Clean-Code Lens

- Give each security behavior its own test name.
- Keep fake attack strings harmless and local.
- Prefer deterministic helpers over real network calls.
- Store release evidence in a checklist or README section.
- Document what the tests do not cover.

## 🧪 Practice Tasks

1. Add a test proving HTML output escapes a script-shaped title.
2. Add a test proving external redirect targets fall back to `/`.
3. Add a test proving unknown sort fields use a safe default.
4. Add a test proving a tampered session token is rejected.
5. Add a test proving another user's private record is not returned.
6. Create a `SECURITY_REVIEW.md` note with tested controls and residual risks.

## ✅ Knowledge Check

1. What is a security regression test?
2. Why should tests include attack-shaped strings?
3. Why should each security test protect one clear rule?
4. What is one thing a passing security test suite does not prove?
5. Why should review evidence be written into the repository?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: executable guard against old bug returning
  CONSIDER: prove input is treated as data
  CONSIDER: clear failure signal
  CONSIDER: no full audit, no production config proof
  WATCH: evidence must survive handoff and maintenance
END
```

## 🔗 Resources

- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python documentation: html](https://docs.python.org/3.14/library/html.html)
- [Official Python documentation: hmac](https://docs.python.org/3.14/library/hmac.html)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [OWASP Secure Coding Practices Quick Reference Guide](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/)

## 🧭 Takeaways

- Security fixes deserve regression tests.
- Tests should cover negative cases and unsafe-looking inputs.
- Evidence should be written down with clear residual-risk notes.
