from dataclasses import dataclass


@dataclass
class Counter:
    count: int = 0

    def increment(self) -> int:
        self.count += 1
        return self.count

    def reset(self) -> int:
        self.count = 0
        return self.count

    def label_text(self) -> str:
        click_word = "click" if self.count == 1 else "clicks"
        return f"{self.count} {click_word}"


def demo() -> None:
    counter = Counter()
    counter.increment()
    counter.increment()
    print(counter.label_text())
    counter.reset()
    print(counter.label_text())


if __name__ == "__main__":
    demo()
