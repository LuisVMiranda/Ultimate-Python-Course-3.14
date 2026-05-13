# JSON Save Data And Schema Validation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why JSON is useful for beginner game saves.
- Convert simple profile data into JSON-compatible dictionaries.
- Validate loaded data before using it.
- Reject missing, wrong-type, or out-of-range fields.

## 🧠 Layman Explanation

JSON is a plain-text storage format that looks like labeled boxes. Each box has a name and a value. A save file is useful only when your game checks that the boxes are present and contain sensible values.

> Key mental model: loading JSON is not the same as accepting JSON.

## 🌍 Why This Matters

Many professional tools use JSON for configuration, metadata, and small local data files. It is readable, portable, and built into Python. The risk is that JSON can be malformed, incomplete, old, or manually edited, so game code must validate it.

## 📚 Concept Walkthrough

| JSON Concern | Risk | Defensive Habit |
|---|---|---|
| Missing key | Game crashes with `KeyError` | Check required keys |
| Wrong type | Score becomes text | Use `isinstance` checks |
| Bad range | Volume becomes `9000` | Clamp or reject values |
| Unknown version | Old save format breaks new code | Store `schema_version` |

## 💻 Code Example

```python
import json
from dataclasses import dataclass, asdict


CURRENT_SCHEMA_VERSION = 1


@dataclass(frozen=True)
class GameProfile:
    schema_version: int
    player_name: str
    highest_level_unlocked: int
    best_score: int
    muted: bool


def default_profile() -> GameProfile:
    return GameProfile(CURRENT_SCHEMA_VERSION, "Player", 1, 0, False)


def profile_to_json(profile: GameProfile) -> str:
    return json.dumps(asdict(profile), indent=2, sort_keys=True)


def require_int(data: dict[str, object], key: str, minimum: int, maximum: int) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{key} must be an integer.")
    if value < minimum or value > maximum:
        raise ValueError(f"{key} is outside the allowed range.")
    return value


def load_profile_from_text(text: str) -> GameProfile:
    raw = json.loads(text)
    if not isinstance(raw, dict):
        raise ValueError("Profile save must be a JSON object.")

    schema_version = require_int(raw, "schema_version", 1, CURRENT_SCHEMA_VERSION)
    player_name = raw.get("player_name")
    muted = raw.get("muted")

    if not isinstance(player_name, str) or not player_name.strip():
        raise ValueError("player_name must be non-empty text.")
    if len(player_name) > 24:
        raise ValueError("player_name is too long for the profile screen.")
    if not isinstance(muted, bool):
        raise ValueError("muted must be true or false.")

    return GameProfile(
        schema_version=schema_version,
        player_name=player_name.strip(),
        highest_level_unlocked=require_int(raw, "highest_level_unlocked", 1, 12),
        best_score=require_int(raw, "best_score", 0, 999_999),
        muted=muted,
    )


if __name__ == "__main__":
    saved_text = profile_to_json(default_profile())
    print(saved_text)
    print(load_profile_from_text(saved_text))
```

The `json` module can decode text into Python values, but your validation rules decide whether those values are acceptable for the game.

## ⚠️ Common Mistakes

- Calling `json.load()` and immediately trusting every field.
- Forgetting that `bool` is a subclass of `int` in Python, so `True` can pass a loose integer check.
- Saving data without a `schema_version`.
- Letting user-facing names grow without length limits.

## 💡 Reminder

A valid JSON file can still be invalid for your game.

## 🧼 Clean-Code Lens

- Put validation in small helper functions.
- Keep allowed ranges close to the fields they protect.
- Return typed objects after validation, not loose dictionaries everywhere.
- Make error messages useful for recovery without exposing private machine paths.

## 🧪 Practice Tasks

1. Add a validated `text_speed` field from 1 through 5.
2. Decide whether `difficulty` should be free text or a fixed set of values.
3. Add a test case idea for a missing `best_score`.
4. Explain why `schema_version` helps future updates.

## ✅ Knowledge Check

1. What does JSON give you that a custom text format does not?
2. Why should loaded JSON be checked before use?
3. Why does the example reject booleans for integer fields?
4. What is one benefit of `schema_version`?
5. What should happen when a save file is valid JSON but has an impossible score?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: int check, bool rejection, minimum 1, maximum 5
END

TASK 2
BEGIN
  CONSIDER: allowed names, typo prevention, future UI choices
END

TASK 3
BEGIN
  CONSIDER: missing key, ValueError, default only if policy says so
END

TASK 4
BEGIN
  CONSIDER: migration, old saves, explicit format contract
END
```

## 🔗 Resources

- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [JSON official site](https://www.json.org/json-en.html)

## 🧭 Takeaways

- JSON is convenient, readable, and built into Python.
- Validation is the real safety layer.
- A typed profile object is easier to trust than a loose dictionary.

