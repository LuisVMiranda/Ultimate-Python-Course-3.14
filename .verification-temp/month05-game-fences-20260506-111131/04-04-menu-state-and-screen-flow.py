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
