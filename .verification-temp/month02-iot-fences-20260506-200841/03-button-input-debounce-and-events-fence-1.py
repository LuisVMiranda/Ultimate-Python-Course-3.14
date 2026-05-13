from dataclasses import dataclass


@dataclass(frozen=True)
class ButtonEvent:
    kind: str
    time_seconds: float


class DebouncedButton:
    def __init__(self, debounce_seconds: float = 0.03) -> None:
        if debounce_seconds <= 0:
            raise ValueError("debounce_seconds must be positive")
        self.debounce_seconds = debounce_seconds
        self._stable_pressed = False
        self._candidate_pressed = False
        self._candidate_since = 0.0

    def update(self, raw_pressed: bool, now: float) -> ButtonEvent | None:
        if raw_pressed != self._candidate_pressed:
            self._candidate_pressed = raw_pressed
            self._candidate_since = now
            return None

        waited_long_enough = now - self._candidate_since >= self.debounce_seconds
        if waited_long_enough and self._stable_pressed != self._candidate_pressed:
            self._stable_pressed = self._candidate_pressed
            kind = "pressed" if self._stable_pressed else "released"
            return ButtonEvent(kind, now)
        return None


def collect_events(samples: list[tuple[float, bool]]) -> list[ButtonEvent]:
    button = DebouncedButton(debounce_seconds=0.05)
    events: list[ButtonEvent] = []
    for now, raw_pressed in samples:
        event = button.update(raw_pressed, now)
        if event is not None:
            events.append(event)
    return events


def main() -> None:
    samples = [
        (0.00, False),
        (0.01, True),
        (0.02, False),
        (0.03, True),
        (0.09, True),
        (0.20, False),
        (0.26, False),
    ]
    for event in collect_events(samples):
        print(event.kind, "at", event.time_seconds)


if __name__ == "__main__":
    main()
