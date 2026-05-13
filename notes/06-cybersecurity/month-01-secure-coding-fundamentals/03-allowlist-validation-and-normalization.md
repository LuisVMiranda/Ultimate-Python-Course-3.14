# 03 - Allowlist Validation and Normalization

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain allowlist validation in plain language.
- Normalize text before comparing it.
- Use `re.fullmatch()` for whole-field checks.
- Return friendly validation errors without exposing internals.
- Test accepted and rejected values.

## 🧠 Layman Explanation

An allowlist is a guest list. If your event allows only registered guests, you check whether a person is on the list. You do not try to remember every possible stranger in the world.

In code, allowlists are usually safer than denylists. A denylist says "block these known bad things." An allowlist says "accept only these known good shapes or values."

> Mental model: define what good input looks like, then reject everything else politely.

## 🌍 Why This Matters

Real applications validate usernames, roles, ticket IDs, product codes, dates, quantities, tags, regions, and report names. These values later control permissions, files, database filters, or display text. If the program accepts surprising values, later code becomes harder to protect.

## 📚 Concept Walkthrough

| Technique | Purpose | Example |
|---|---|---|
| Trim whitespace | Remove accidental space | `" admin "` becomes `"admin"` |
| Normalize case | Compare consistently | `"Viewer"` becomes `"viewer"` |
| Length limit | Stop huge or empty values | 3 to 32 characters |
| Allowlist set | Limit to known choices | `viewer`, `editor`, `analyst` |
| Full regex match | Check the whole field | `TICKET-1234` |

Regex means regular expression: a pattern language for text. In security-sensitive validation, prefer whole-field matching with `fullmatch()` so extra characters cannot hide before or after the valid part.

## 💻 Code Example

```python
import re
import unittest


ROLE_ALLOWLIST = {"viewer", "editor", "analyst"}
TICKET_PATTERN = re.compile(r"TICKET-[0-9]{4}")


def normalize_role(raw_role: str) -> str:
    return raw_role.strip().lower()


def validate_role(raw_role: str) -> tuple[bool, str]:
    role = normalize_role(raw_role)
    if role not in ROLE_ALLOWLIST:
        return False, "Role must be viewer, editor, or analyst."
    return True, role


def validate_ticket_id(raw_ticket: str) -> tuple[bool, str]:
    ticket = raw_ticket.strip().upper()
    if not TICKET_PATTERN.fullmatch(ticket):
        return False, "Ticket ID must look like TICKET-1234."
    return True, ticket


class ValidationTests(unittest.TestCase):
    def test_role_normalizes_case_and_space(self) -> None:
        self.assertEqual(validate_role(" Editor "), (True, "editor"))

    def test_role_rejects_unknown_role(self) -> None:
        self.assertFalse(validate_role("owner")[0])

    def test_ticket_requires_full_match(self) -> None:
        self.assertEqual(validate_ticket_id("ticket-0420"), (True, "TICKET-0420"))
        self.assertFalse(validate_ticket_id("TICKET-0420-extra")[0])


if __name__ == "__main__":
    unittest.main()
```

This example shows both syntactic validation and controlled vocabulary validation. The tests protect the rule from accidental weakening.

## ⚠️ Common Mistakes

| Mistake | Why It Fails | Safer Habit |
|---|---|---|
| Using `re.search()` for a field | Valid text can be hidden inside invalid text | Use `fullmatch()` |
| Denying only `<script>` | Many dangerous contexts exist | Allow known safe shapes |
| Forgetting whitespace | `"admin "` may compare differently | Normalize before checking |
| Returning stack traces to users | Reveals internals | Return friendly messages |
| No rejected-value tests | Rules can loosen unnoticed | Test bad examples too |

## 💡 Reminder

Validate the whole value, not just one suspicious piece of it.

## 🧼 Clean-Code Lens

- Put validation rules near named constants.
- Return simple `(ok, value_or_message)` results for beginner tools.
- Keep normalization separate from authorization.
- Write tests for accepted, rejected, and edge-case values.
- Use error messages that help users without revealing implementation details.

## 🧪 Practice Tasks

1. Add a `status` allowlist with `open`, `waiting`, and `closed`.
2. Add a `PROJECT-999` style project-code validator.
3. Write one accepted test and two rejected tests for the project code.
4. Explain why `fullmatch()` is safer than `search()` for a structured field.

## ✅ Knowledge Check

1. What is an allowlist?
2. Why should text often be normalized before validation?
3. What does `re.fullmatch()` protect against?
4. Why should rejected examples appear in tests?
5. Why should validation messages avoid internal details?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: constant set, strip, lower or upper, fullmatch, rejected tests
  WATCH: partial matches, vague rules, hidden whitespace
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: known good, consistent comparison, whole field, regression, information leak
END
```

## 🔗 Resources

- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
- [Python 3.14 Tutorial: More Control Flow Tools](https://docs.python.org/3.14/tutorial/controlflow.html)

## 🧭 Takeaways

- Allowlists describe accepted values directly.
- Normalization makes comparisons predictable.
- `fullmatch()` is the right default for whole-field regex validation.
- Good validation code is small, named, and tested.
- Helpful errors should guide users without exposing internals.
