# Menu State and Screen Flow

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a game menu as a state machine.
- Model title, play, pause, win, and quit screens.
- Validate UI commands before changing screens.
- Test screen transitions without drawing a window.

## 🧠 Layman Explanation

A menu is not just decoration. It is the front door of the game. It decides whether the player is starting, pausing, reading the win screen, changing settings, or leaving.

The clean way to think about menus is the same way you handled text adventures: screens are states, and buttons or keys are commands. A title screen can go to play. A pause screen can resume. A win screen can restart. Invalid commands should be ignored or explained instead of crashing.

> Key mental model: a menu is a state machine the player can see.

## 🌍 Why This Matters

Players judge a game quickly. A clear menu makes the project feel intentional, and a clear state model keeps the code maintainable. Even a small portfolio prototype benefits from a title screen, pause flow, restart option, and quit boundary.

| Screen | Job |
|---|---|
| Title | Introduce the game and start flow |
| Playing | Let gameplay update |
| Paused | Stop gameplay updates but keep context |
| Won | Show completion and restart choice |
| Quit | Tell the outer loop to close |

## 📚 Concept Walkthrough

The example below uses `Enum` for screens and commands. A transition function receives the current screen and a command, then returns the next screen. It does not draw buttons. It does not read the keyboard. It only decides what screen should come next.

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Screen state | The current UI mode | title, playing, paused |
| Command | A validated player intention | start, pause, resume |
| Transition | Legal movement between screens | title -> playing |
| Invalid command | Input that does not apply now | pause from title |

## 💻 Code Example

```python
from __future__ import annotations

from enum import Enum, auto
import unittest


class Screen(Enum):
    TITLE = auto()
    PLAYING = auto()
    PAUSED = auto()
    WON = auto()
    QUIT = auto()


class Command(Enum):
    START = auto()
    PAUSE = auto()
    RESUME = auto()
    RESTART = auto()
    WIN = auto()
    QUIT = auto()
    NONE = auto()


LEGAL_TRANSITIONS = {
    (Screen.TITLE, Command.START): Screen.PLAYING,
    (Screen.TITLE, Command.QUIT): Screen.QUIT,
    (Screen.PLAYING, Command.PAUSE): Screen.PAUSED,
    (Screen.PLAYING, Command.WIN): Screen.WON,
    (Screen.PLAYING, Command.QUIT): Screen.QUIT,
    (Screen.PAUSED, Command.RESUME): Screen.PLAYING,
    (Screen.PAUSED, Command.RESTART): Screen.PLAYING,
    (Screen.PAUSED, Command.QUIT): Screen.QUIT,
    (Screen.WON, Command.RESTART): Screen.PLAYING,
    (Screen.WON, Command.QUIT): Screen.QUIT,
}


def next_screen(current: Screen, command: Command) -> Screen:
    if command is Command.NONE:
        return current
    return LEGAL_TRANSITIONS.get((current, command), current)


def command_from_key_name(key_name: str) -> Command:
    normalized = key_name.strip().lower()
    mapping = {
        "enter": Command.START,
        "escape": Command.QUIT,
        "p": Command.PAUSE,
        "space": Command.RESUME,
        "r": Command.RESTART,
    }
    return mapping.get(normalized, Command.NONE)


def screen_message(screen: Screen) -> str:
    messages = {
        Screen.TITLE: "Press Enter to start or Escape to quit.",
        Screen.PLAYING: "Collect coins. Press P to pause.",
        Screen.PAUSED: "Paused. Press Space to resume, R to restart, or Escape to quit.",
        Screen.WON: "You win. Press R to restart or Escape to quit.",
        Screen.QUIT: "Closing game.",
    }
    return messages[screen]


class MenuStateTests(unittest.TestCase):
    def test_title_can_start_or_quit(self) -> None:
        self.assertIs(next_screen(Screen.TITLE, Command.START), Screen.PLAYING)
        self.assertIs(next_screen(Screen.TITLE, Command.QUIT), Screen.QUIT)

    def test_invalid_transition_keeps_current_screen(self) -> None:
        self.assertIs(next_screen(Screen.TITLE, Command.PAUSE), Screen.TITLE)

    def test_playing_can_pause_and_win(self) -> None:
        self.assertIs(next_screen(Screen.PLAYING, Command.PAUSE), Screen.PAUSED)
        self.assertIs(next_screen(Screen.PLAYING, Command.WIN), Screen.WON)

    def test_key_names_are_normalized(self) -> None:
        self.assertIs(command_from_key_name(" Enter "), Command.START)
        self.assertIs(command_from_key_name("unknown"), Command.NONE)

    def test_each_screen_has_player_message(self) -> None:
        for screen in Screen:
            self.assertTrue(screen_message(screen))


if __name__ == "__main__":
    unittest.main()
```

The same transition function can drive keyboard controls, menu buttons, or controller input later. The important part is that the game has one legal map of screens.

## ⚠️ Common Mistakes

- Tracking menus with scattered booleans like `is_paused`, `is_won`, and `is_menu`.
- Letting pause input still update gameplay movement.
- Forgetting to handle restart from win state.
- Treating unknown keys as crashes.
- Drawing a menu before deciding what screen the game is actually in.

## 💡 Reminder

If the player can be in only one screen at a time, model that screen explicitly.

## 🧼 Clean-Code Lens

- Use an enum or similarly clear constants for screens.
- Keep transition rules in one place.
- Normalize raw input before it reaches UI state.
- Make invalid commands harmless and predictable.
- Keep menu state separate from drawing code.

## 🧪 Practice Tasks

1. Add a `SETTINGS` screen and a legal transition from title.
2. Add a `BACK` command for returning from settings to title.
3. Write a test that pause cannot happen from the win screen.
4. Add controller-style command names without changing `next_screen()`.
5. Draft menu copy for title, pause, and win screens.

## ✅ Knowledge Check

1. Why is a menu a state machine?
2. What does `next_screen()` do with invalid commands?
3. Why are raw key names converted into commands first?
4. Why is `Screen.QUIT` modeled as a state?
5. What problem happens when menu flow is tracked with many booleans?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: current screen, command, legal transition
END

CHECK 2
BEGIN
  LOOK AT: dictionary get default, current screen
END

CHECK 3
BEGIN
  SEPARATE: device input, player intention, UI rule
END

CHECK 4
BEGIN
  CONSIDER: outer loop signal, clean shutdown, explicit flow
END

CHECK 5
BEGIN
  WATCH: contradictory states, hidden bugs, unclear transitions
END
```

## 🔗 Resources

- [Official Python 3.14 enum documentation](https://docs.python.org/3.14/library/enum.html)
- [pygame-ce event documentation](https://pyga.me/docs/ref/event.html)
- [pygame-ce key documentation](https://pyga.me/docs/ref/key.html)

## 🧭 Takeaways

- Menus are visible state machines.
- Legal transitions should be centralized and testable.
- Input devices should produce commands instead of directly mutating screen state.
