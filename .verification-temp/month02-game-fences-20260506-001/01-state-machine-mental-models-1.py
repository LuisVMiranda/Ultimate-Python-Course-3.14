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
