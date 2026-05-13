from dataclasses import dataclass, field
from threading import Event


@dataclass(frozen=True)
class BatchItem:
    label: str
    units: int


@dataclass
class BatchProgress:
    completed_labels: list[str] = field(default_factory=list)
    failed_labels: list[str] = field(default_factory=list)
    cancelled: bool = False

    def summary(self, total: int) -> str:
        status = "cancelled" if self.cancelled else "finished"
        return f"{status}: {len(self.completed_labels)} completed, {len(self.failed_labels)} failed, {total} total"


def process_item(item: BatchItem) -> str:
    if not item.label.strip():
        raise ValueError("Item label cannot be blank.")
    if item.units < 1:
        raise ValueError("Item units must be positive.")
    return item.label.strip()


def run_batch(items: list[BatchItem], cancel_event: Event, cancel_after: int | None = None) -> BatchProgress:
    progress = BatchProgress()
    for index, item in enumerate(items):
        if cancel_event.is_set():
            progress.cancelled = True
            break
        try:
            progress.completed_labels.append(process_item(item))
        except ValueError:
            progress.failed_labels.append(item.label or "<blank>")
        if cancel_after is not None and index + 1 >= cancel_after:
            cancel_event.set()
    return progress


def demo() -> None:
    items = [
        BatchItem("fictional-invoices.csv", 3),
        BatchItem("fictional-inventory.csv", 2),
        BatchItem("fictional-support.csv", 1),
    ]
    cancel_event = Event()
    progress = run_batch(items, cancel_event, cancel_after=2)
    print(progress.summary(total=len(items)))
    print(progress.completed_labels)


if __name__ == "__main__":
    demo()