from dataclasses import dataclass


@dataclass
class FormState:
    saved: bool = False
    cleared: bool = False
    closed: bool = False
    status: str = "Ready."


class CommandRouter:
    def __init__(self, state: FormState) -> None:
        self.state = state

    def save_record(self) -> None:
        self.state.saved = True
        self.state.status = "Record saved."

    def clear_form(self) -> None:
        self.state.cleared = True
        self.state.status = "Form cleared."

    def quit_app(self) -> None:
        self.state.closed = True
        self.state.status = "Closing."

    def run(self, command_name: str) -> None:
        commands = {
            "save_record": self.save_record,
            "clear_form": self.clear_form,
            "quit_app": self.quit_app,
        }
        command = commands.get(command_name)
        if command is None:
            raise ValueError(f"Unknown command: {command_name}")
        command()


if __name__ == "__main__":
    state = FormState()
    router = CommandRouter(state)
    router.run("save_record")
    print(state.status)
