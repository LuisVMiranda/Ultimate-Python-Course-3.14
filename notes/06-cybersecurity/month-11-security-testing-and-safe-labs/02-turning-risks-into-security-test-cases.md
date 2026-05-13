# 02 - Turning Risks Into Security Test Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Convert a security risk into a focused test case.
- Use `unittest` assertions to check defensive behavior.
- Test safe failure paths without attacking a real system.
- Write failure messages that help a developer fix the issue.

## 🧠 Layman Explanation

A security test case is a rehearsal for a bad situation. Instead of waiting for a real mistake, you create a harmless example and ask, "Does the code still protect us?"

For example, you do not need a real attacker to test input validation. You can pass a suspicious string into a local function and confirm that the function rejects it.

> Mental model: a good security test names the risk, sets up a harmless example, and checks the promised control.

## 🌍 Why This Matters

Security work becomes practical when risks turn into repeatable checks. Teams can run those checks during development, before releases, and after bug fixes. This is how defensive knowledge becomes everyday engineering discipline.

The goal is not to make dramatic tests. The goal is to make precise tests that fail when a protection disappears.

## 📚 Concept Walkthrough

| Risk | Control | Test Question |
|---|---|---|
| Path traversal | Keep paths inside an approved root | Does `../` get rejected? |
| Weak validation | Allow only expected formats | Does invalid input fail closed? |
| Secret leakage | Redact before output | Is the raw secret absent? |
| Access bypass | Deny by default | Is another user's record blocked? |
| Verbose errors | Public-safe messages | Does the user see a neutral message? |

## 💻 Code Example

```python
from __future__ import annotations

import re
import unittest
from pathlib import Path


USERNAME_RE = re.compile(r"^[a-z][a-z0-9_-]{2,31}$")


def normalize_username(raw_value: str) -> str:
    candidate = raw_value.strip().lower()
    if not USERNAME_RE.fullmatch(candidate):
        raise ValueError("username must use safe account-name characters")
    return candidate


def ensure_child_path(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path is outside the approved lab root")
    return resolved_candidate


class SecurityBehaviorTests(unittest.TestCase):
    def test_username_accepts_expected_account_name(self) -> None:
        self.assertEqual("analyst_01", normalize_username(" Analyst_01 "))

    def test_username_rejects_script_like_text(self) -> None:
        with self.assertRaisesRegex(ValueError, "safe account-name"):
            normalize_username("<script>alert(1)</script>")

    def test_path_boundary_rejects_parent_escape(self) -> None:
        root = Path.cwd() / ".verification-temp" / "month11-risk-tests" / "approved"
        root.mkdir(parents=True, exist_ok=True)
        outside = root.parent / "outside.txt"
        with self.assertRaisesRegex(ValueError, "outside"):
            ensure_child_path(root, outside)


if __name__ == "__main__":
    unittest.main()
```

Each test is small and direct. It does not run a scanner, open a socket, or touch a real service. It checks defensive behavior in code the learner controls.

## ⚠️ Common Mistakes

- Writing a test that checks the implementation detail instead of the security promise.
- Using random live data, which makes failures hard to reproduce.
- Testing only happy paths.
- Making the failure message too vague to guide repair.
- Adding aggressive payload lists without understanding what control is being tested.

## 💡 Reminder

A security test is useful when a future developer can read it and understand which protection must not regress.

## 🧼 Clean-Code Lens

- Name test methods after the behavior they protect.
- Keep one main security promise per test.
- Use `assertRaisesRegex` when the error message matters.
- Test allow and reject paths.
- Keep fixtures close to the test unless they are reused across many files.

## 🧪 Practice Tasks

1. Add a test for a username that starts with a number.
2. Add a test for a username that is too short.
3. Write a function that validates a fictional ticket ID like `TCK-1001`.
4. Write one passing and one failing test for that ticket ID validator.
5. Improve an error message so it tells the developer which boundary failed.

## ✅ Knowledge Check

1. What is the difference between a risk and a control?
2. Why should a security test include a reject path?
3. Why is a local function test safer than testing a live website?
4. What does `assertRaisesRegex` prove in the example?
5. Why should tests avoid unclear failure messages?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: possible harm, protective behavior, expected guarantee
END

QUESTION 2
BEGIN
  CONSIDER: fail closed, regression detection, unsafe input
END

QUESTION 3
BEGIN
  CONSIDER: authorization, no network, deterministic fixture
END

QUESTION 4
BEGIN
  CONSIDER: exception type, message pattern, boundary reason
END

QUESTION 5
BEGIN
  CONSIDER: faster repair, clear control, less guessing
END
```

## 🔗 Resources

- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

## 🧭 Takeaways

- Security risks become useful when they are converted into repeatable tests.
- Tests should prove both allowed and rejected behavior.
- Harmless local examples are enough to teach defensive test design.
- Clear failure messages make security fixes less mysterious.

