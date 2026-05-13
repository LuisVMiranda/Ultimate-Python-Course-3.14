from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class AppCommand:
    name: str
    label: str
    shortcut: str
    description: str


class CommandRouter:
    def __init__(self) -> None:
        self._commands: dict[str, Callable[[], str]] = {}

    def register(self, command: AppCommand, handler: Callable[[], str]) -> None:
        if command.name in self._commands:
            raise ValueError(f"Command already registered: {command.name}")
        self._commands[command.name] = handler

    def run(self, command_name: str) -> str:
        try:
            handler = self._commands[command_name]
        except KeyError as exc:
            raise ValueError(f"Unknown command: {command_name}") from exc
        return handler()


COMMANDS = [
    AppCommand("new", "New", "Ctrl+N", "Start a new document."),
    AppCommand("open", "Open...", "Ctrl+O", "Choose a local file."),
    AppCommand("save", "Save", "Ctrl+S", "Save current work."),
    AppCommand("settings", "Settings...", "Ctrl+,", "Open preferences."),
    AppCommand("quit", "Quit", "Ctrl+Q", "Close the app."),
]


def build_router() -> CommandRouter:
    router = CommandRouter()
    for command in COMMANDS:
        router.register(command, lambda label=command.label: f"Ran {label}")
    return router


def main() -> None:
    router = build_router()
    for command in COMMANDS:
        print(f"{command.label:12} {command.shortcut:8} -> {router.run(command.name)}")


if __name__ == "__main__":
    main()