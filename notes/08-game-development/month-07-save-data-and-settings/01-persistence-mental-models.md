# Persistence Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain persistence in plain language.
- Decide which game facts belong in a save profile.
- Separate temporary gameplay state from long-term profile state.
- Avoid saving personal or unnecessary data.

## 🧠 Layman Explanation

Persistence means the game remembers useful things after the program closes. It is like putting a bookmark in a book: the bookmark should remember the page, not every thought you had while reading.

> Key mental model: save the smallest useful truth needed to continue later.

## 🌍 Why This Matters

Real games and interactive tools need player trust. If a game forgets progress, overwrites settings, or stores too much personal information, the player feels the software is careless. Professional persistence is about correctness, privacy, recovery, and restraint.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Runtime state | Data needed while the game is running | Current frame, pressed keys, temporary animations |
| Save profile | Data worth keeping after exit | Level unlocked, best score, selected difficulty |
| Settings | Player preferences | Volume, text speed, color mode |
| Boundary input | Data from outside trusted code | Any loaded file, even one your game created earlier |

## 💻 Code Example

```python
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class RunState:
    level_id: str
    score_this_run: int
    player_x: int
    player_y: int


@dataclass(frozen=True)
class ProfileState:
    player_name: str
    highest_level_unlocked: int
    best_score: int
    muted: bool


def finish_run(profile: ProfileState, run: RunState) -> ProfileState:
    unlocked = max(profile.highest_level_unlocked, int(run.level_id.removeprefix("level-")))
    best_score = max(profile.best_score, run.score_this_run)
    return ProfileState(
        player_name=profile.player_name,
        highest_level_unlocked=unlocked,
        best_score=best_score,
        muted=profile.muted,
    )


def profile_to_save_data(profile: ProfileState) -> dict[str, object]:
    return asdict(profile)


if __name__ == "__main__":
    current_profile = ProfileState("Player", 1, 1200, False)
    completed_run = RunState("level-2", 1800, 7, 4)
    updated = finish_run(current_profile, completed_run)
    print(profile_to_save_data(updated))
```

This example saves durable profile facts, not temporary coordinates. The run may use `player_x` and `player_y`, but the profile only keeps the facts that matter next time.

## ⚠️ Common Mistakes

- Saving every object in memory instead of designing a small profile.
- Storing personal details when a display name or anonymous profile is enough.
- Treating a loaded save file as trusted just because the game wrote it.
- Saving volatile facts, such as pressed keys or animation timers.

## 💡 Reminder

Before writing a save file, ask: "Will the player need this after closing the game?"

## 🧼 Clean-Code Lens

- Keep runtime state and profile state as separate data structures.
- Use clear names such as `best_score`, `muted`, and `highest_level_unlocked`.
- Save stable values, not live objects.
- Keep privacy in mind: avoid names, emails, device IDs, or paths unless truly needed.

## 🧪 Practice Tasks

1. List five facts a puzzle game should save.
2. List five facts a puzzle game should not save.
3. Add a `color_mode` setting to the profile data model.
4. Explain why loaded save data should be validated.

## ✅ Knowledge Check

1. What is the difference between runtime state and save profile state?
2. Why should a game avoid saving every in-memory object?
3. Which is safer to store: a player email or a local display name?
4. Why is save data considered boundary input?
5. What kind of data usually belongs in settings?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: level, score, unlocked content, settings, achievements
END

TASK 2
BEGIN
  CONSIDER: current key presses, frame counters, temporary particles, private data, live objects
END

TASK 3
BEGIN
  CONSIDER: field name, allowed values, default, validation later
END

TASK 4
BEGIN
  CONSIDER: files can be edited, corrupted, old, incomplete, too large
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: data types](https://docs.python.org/3.14/library/datatypes.html)
- [Game Programming Patterns: State](https://gameprogrammingpatterns.com/state.html)

## 🧭 Takeaways

- Persistence is a design choice, not a file-writing shortcut.
- Save only durable, useful, privacy-respecting facts.
- Treat save data as external input that must be checked.

