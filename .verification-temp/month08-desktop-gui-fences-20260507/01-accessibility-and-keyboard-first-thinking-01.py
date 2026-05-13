from dataclasses import dataclass


@dataclass(frozen=True)
class CommandSpec:
    name: str
    shortcut: str
    purpose: str


COMMANDS = [
    CommandSpec("save_record", "Ctrl+S", "Validate and save the current form."),
    CommandSpec("clear_form", "Ctrl+L", "Clear fields after confirmation."),
    CommandSpec("quit_app", "Ctrl+Q", "Close the application."),
]


def describe_commands(commands: list[CommandSpec]) -> list[str]:
    return [f"{command.shortcut}: {command.purpose}" for command in commands]


if __name__ == "__main__":
    for line in describe_commands(COMMANDS):
        print(line)
