# Testing Form And Session Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test form parsing and validation without opening a browser.
- Test safe rendering of preserved form values.
- Test session signing and flash-message behavior.
- Separate fast unit tests from slower manual browser checks.

## 🧠 Layman Explanation

A form workflow has several small promises: parse the body, reject bad data, save good data, redirect, and show a message once. Testing each promise separately is easier than clicking around and hoping the whole app works.

> Key mental model: test the business promises underneath the web page.

## 🌍 Why This Matters

Professional web teams use tests to prevent regressions. A bug in validation can corrupt data. A bug in escaping can create a security issue. A bug in sessions can make user feedback unreliable. Browser testing has value, but most backend behavior should be proven with direct, fast tests first.

## 📚 Concept Walkthrough

| Test Target | What To Prove | Typical Tool |
|---|---|---|
| Parser | Raw body becomes fields | Unit test with bytes. |
| Validator | Bad fields return errors | Unit test with dictionaries. |
| Renderer | User values are escaped | String assertions. |
| Session signer | Tampered cookie fails | Unit test with changed signature. |
| Handler | Success redirects and stores data | Fake storage and fake session store. |
| Manual browser check | Integrated screen behavior | Local server after unit tests pass. |

## 💻 Code Example

These tests are intentionally direct. They do not need a live `http.server` process.

```python
import unittest


def validate_company(value: str) -> list[str]:
    cleaned = value.strip()
    if not cleaned:
        return ["Company is required."]
    if len(cleaned) > 80:
        return ["Company must be 80 characters or fewer."]
    return []


def render_company_value(value: str) -> str:
    from html import escape

    return f'<input name="company" value="{escape(value, quote=True)}">'


def fake_sign(value: str) -> str:
    return f"{value}.signature"


def fake_verify(signed_value: str) -> str | None:
    if signed_value.endswith(".signature"):
        return signed_value.removesuffix(".signature")
    return None


class FormWorkflowTests(unittest.TestCase):
    def test_blank_company_is_rejected(self) -> None:
        self.assertEqual(validate_company("  "), ["Company is required."])

    def test_company_value_is_escaped_for_html_attribute(self) -> None:
        html = render_company_value('A&B "Labs"')
        self.assertIn("A&amp;B", html)
        self.assertIn("&quot;Labs&quot;", html)

    def test_tampered_cookie_fails_verification(self) -> None:
        signed = fake_sign("session-123")
        self.assertEqual(fake_verify(signed), "session-123")
        self.assertIsNone(fake_verify(signed + "tampered"))


if __name__ == "__main__":
    unittest.main()
```

In the real capstone, use the actual session signing helper from the app rather than `fake_sign()`. Fakes are useful when a handler test needs a predictable collaborator.

## ⚠️ Common Mistakes

- Testing only the final rendered page and missing validation edge cases.
- Using real filesystem storage in every test.
- Depending on a live local server for simple parser and validator checks.
- Testing that an error exists without checking which field caused it.
- Forgetting to test tampered or missing session cookies.

## 💡 Reminder

Most web bugs are easier to test below the browser level.

## 🧼 Clean-Code Lens

- Put validation in functions that tests can call directly.
- Keep renderers pure so tests can inspect returned HTML.
- Use temporary storage for integration tests.
- Use fakes for time, storage, and session collaborators when needed.
- Add one manual smoke check after automated tests pass.

## 🧪 Practice Tasks

1. Test that an invalid posting URL creates a `posting_url` error.
2. Test that a valid application command contains stripped company and role values.
3. Test that an escaped role value does not render raw `<script>` text.
4. Test that a flash message is returned once and then disappears.

## ✅ Knowledge Check

1. Why should validation tests avoid a live server?
2. What should a renderer test check when user input contains quotes?
3. Why is temporary storage useful for handler tests?
4. What session behavior should be tested after a redirect?
5. What is the difference between a fake collaborator and the real production implementation?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: speed, direct edge cases, fewer moving parts
END

QUESTION 2
BEGIN
  WATCH: attribute escaping, quote=True, no raw markup
END

QUESTION 3
BEGIN
  USE: isolation, repeatability, no real user data
END

QUESTION 4
BEGIN
  CHECK: flash exists once, redirect target, then empty
END

QUESTION 5
BEGIN
  COMPARE: predictable test double, real security/storage behavior
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Python 3.14 `html` documentation](https://docs.python.org/3.14/library/html.html)

## 🧭 Takeaways

- Test parsers, validators, renderers, sessions, and handlers separately.
- Use browser checks to confirm integration, not to replace unit tests.
- Include negative tests for invalid input and tampered session data.
- Good tests make refactoring web workflows less risky.
