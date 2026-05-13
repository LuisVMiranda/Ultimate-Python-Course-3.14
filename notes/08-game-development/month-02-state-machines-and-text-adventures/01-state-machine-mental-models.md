# State Machine Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a state machine in everyday language.
- Identify common game states such as menu, playing, won, lost, and quit.
- Represent allowed state transitions with small Python functions.
- Avoid tangled loop logic that lets games enter impossible situations.

## 🧠 Layman Explanation

A state machine is like a board-game rule card that says, "If you are here, these are the only legal next moves." A player standing in the hallway can go north or open the door. A player at the main menu can start or quit. A player who already won should not keep collecting items.

The word "state" means the current situation. The word "transition" means a legal move from one situation to another.

> Key mental model: a state machine protects the game from impossible moves.

## 🌍 Why This Matters

Text adventures look simple, but they can become messy fast. Without a state machine, a project often grows into one long loop with dozens of unrelated `if` statements. That makes bugs hard to see: players can collect the same key twice, win after quitting, or enter rooms that should still be locked.

| Game Situation | State-Machine Question | Professional Benefit |
|---|---|---|
| Main menu | Can the player start or quit? | Clear entry point |
| Exploring | Which commands are legal here? | Fewer impossible actions |
| Locked path | What condition unlocks it? | Visible rule boundaries |
| Ending | Should the loop stop? | Clean exit behavior |

A state machine is not only for games. Similar ideas appear in checkout flows, onboarding screens, support tickets, media players, and workflow tools.

## 📚 Concept Walkthrough

Start small. A beginner text adventure can use one enum for the high-level phase and one update function that decides how the phase changes.

| Term | Plain Definition | Text Adventure Example |
|---|---|---|
| State | The current situation | `MENU`, `PLAYING`, `WON`, `QUIT` |
| Event | Something that happened | Player typed `start` |
| Transition | The allowed change | `MENU` becomes `PLAYING` |
| Invalid event | A move not allowed now | Typing `look` at the menu |

The update function should not read from the keyboard. It should receive a clean command and return the next state. That keeps the game testable.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class GamePhase(Enum):
    MENU = "menu"
    PLAYING = "playing"
    WON = "won"
    QUIT = "quit"


@dataclass(frozen=True)
class AdventureState:
    phase: GamePhase = GamePhase.MENU
    scene: str = "gate"
    message: str = "Type start to begin or quit to leave."


def normalize_command(text: str) -> str:
    return text.strip().lower()


def apply_phase_command(state: AdventureState, command_text: str) -> AdventureState:
    command = normalize_command(command_text)

    if state.phase is GamePhase.MENU:
        if command == "start":
            return AdventureState(GamePhase.PLAYING, "gate", "You stand before a quiet gate.")
        if command == "quit":
            return AdventureState(GamePhase.QUIT, state.scene, "You leave before the adventure begins.")
        return AdventureState(state.phase, state.scene, "At the menu, type start or quit.")

    if state.phase is GamePhase.PLAYING:
        if command == "win":
            return AdventureState(GamePhase.WON, state.scene, "You solved the tiny adventure.")
        if command == "quit":
            return AdventureState(GamePhase.QUIT, state.scene, "You step away from the adventure.")
        return AdventureState(state.phase, state.scene, f"You tried: {command or 'nothing'}.")

    return AdventureState(state.phase, state.scene, "The adventure is already finished.")


def is_finished(state: AdventureState) -> bool:
    return state.phase in {GamePhase.WON, GamePhase.QUIT}


if __name__ == "__main__":
    state = AdventureState()
    for command in ["dance", "start", "look", "win", "start"]:
        state = apply_phase_command(state, command)
        print(f"{state.phase.value}: {state.message}")
        if is_finished(state):
            break
```

The example is tiny on purpose. It shows that rules belong in a clear update function before the story becomes larger.

## ⚠️ Common Mistakes

- Treating every command as legal in every state.
- Letting a finished game continue to update as if it were still active.
- Mixing menu behavior, gameplay behavior, and ending behavior in one giant branch.
- Using raw input text without trimming whitespace or normalizing case.
- Hiding state changes inside `print()` statements.

## 💡 Reminder

Before adding more rooms or items, name the situations your game can be in.

## 🧼 Clean-Code Lens

- Use enums or clearly named constants for major phases.
- Put transition logic in one small function at first.
- Return a new state instead of changing hidden global variables.
- Reject invalid commands with helpful feedback.
- Stop updates after final states such as won, lost, or quit.

## 🧪 Practice Tasks

1. Add a `LOST` phase and a command that reaches it during `PLAYING`.
2. Change the menu so `help` explains the available commands.
3. Add a test-like scripted list of commands that reaches `QUIT`.
4. Write down which commands are legal in each phase.
5. Explain why `start` should not restart the game after `WON`.

## ✅ Knowledge Check

1. What is a state in a text adventure?
2. What is a transition?
3. Why should a completed game reject new gameplay commands?
4. Which function in the example owns state transitions?
5. Why is command normalization useful before checking rules?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: current situation, phase, scene, player progress
END

CHECK 2
BEGIN
  CONSIDER: legal movement, event, next state
END

CHECK 3
BEGIN
  WATCH: impossible progress, confusing replay, hidden bugs
END

CHECK 4
BEGIN
  LOOK AT: apply_phase_command, AdventureState
END

CHECK 5
BEGIN
  CONSIDER: whitespace, uppercase input, predictable comparisons
END
```

## 🔗 Resources

- [Official Python 3.14 enum documentation](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 tutorial: control flow tools](https://docs.python.org/3.14/tutorial/controlflow.html)

## 🧭 Takeaways

- A state machine describes allowed game situations and legal movement between them.
- Text adventures need state discipline before they need more story content.
- Small transition functions make game behavior easier to test and explain.
