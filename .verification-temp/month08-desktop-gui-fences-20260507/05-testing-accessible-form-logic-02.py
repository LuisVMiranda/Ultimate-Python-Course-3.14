from dataclasses import dataclass


@dataclass
class CommandState:
    status: str = "Ready."
    clear_count: int = 0


def clear_form(state: CommandState) -> None:
    state.clear_count += 1
    state.status = "Form cleared."


if __name__ == "__main__":
    state = CommandState()
    clear_form(state)
    print(state.status)
