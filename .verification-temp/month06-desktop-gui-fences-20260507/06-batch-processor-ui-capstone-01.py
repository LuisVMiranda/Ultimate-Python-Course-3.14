import argparse
import tkinter as tk
import unittest
from dataclasses import dataclass
from queue import Empty, Queue
from threading import Event, Thread
from time import sleep
from tkinter import ttk


@dataclass(frozen=True)
class BatchRecord:
    label: str
    rows: int

    def safe_label(self) -> str:
        cleaned = self.label.strip()
        if not cleaned:
            raise ValueError("Record label cannot be blank.")
        return cleaned


@dataclass(frozen=True)
class BatchResult:
    label: str
    normalized_name: str
    rows: int


@dataclass(frozen=True)
class BatchMessage:
    kind: str
    detail: str
    completed: int
    total: int


def process_record(record: BatchRecord) -> BatchResult:
    label = record.safe_label()
    if record.rows < 1:
        raise ValueError(f"{label} must contain at least one row.")
    normalized = label.casefold().replace(" ", "-")
    return BatchResult(label=label, normalized_name=normalized, rows=record.rows)


def batch_worker(
    records: list[BatchRecord],
    messages: Queue[BatchMessage],
    cancel_event: Event,
    delay_seconds: float = 0.02,
) -> None:
    total = len(records)
    completed = 0
    failures = 0
    for record in records:
        if cancel_event.is_set():
            messages.put(BatchMessage("cancelled", "Cancel acknowledged.", completed, total))
            return
        try:
            result = process_record(record)
        except ValueError as exc:
            failures += 1
            messages.put(BatchMessage("error", str(exc), completed, total))
        else:
            completed += 1
            detail = f"{result.normalized_name} ({result.rows} rows)"
            messages.put(BatchMessage("progress", detail, completed, total))
        if delay_seconds > 0:
            sleep(delay_seconds)
    detail = f"Batch complete with {completed} completed and {failures} failed."
    messages.put(BatchMessage("done", detail, completed, total))


def drain_messages(messages: Queue[BatchMessage]) -> list[BatchMessage]:
    drained: list[BatchMessage] = []
    while True:
        try:
            drained.append(messages.get_nowait())
        except Empty:
            return drained


def sample_records() -> list[BatchRecord]:
    return [
        BatchRecord("Fictional invoices", 12),
        BatchRecord("Inventory snapshot", 8),
        BatchRecord("Support queue export", 5),
        BatchRecord("Training roster", 7),
    ]


class BatchProcessorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.messages: Queue[BatchMessage] = Queue()
        self.cancel_event = Event()
        self.worker: Thread | None = None
        self.status = tk.StringVar(value="Ready.")
        self.progress = tk.StringVar(value="0 of 0")
        self.log = tk.StringVar(value="No batch has run yet.")

        root.title("Batch Processor UI")
        frame = ttk.Frame(root, padding=12)
        frame.grid(sticky="nsew")
        frame.columnconfigure(0, weight=1)

        ttk.Label(frame, textvariable=self.status).grid(row=0, column=0, sticky="w")
        ttk.Label(frame, textvariable=self.progress).grid(row=1, column=0, sticky="w", pady=(4, 8))
        ttk.Label(frame, textvariable=self.log, wraplength=420).grid(row=2, column=0, sticky="w", pady=(0, 8))

        button_row = ttk.Frame(frame)
        button_row.grid(row=3, column=0, sticky="w")
        self.start_button = ttk.Button(button_row, text="Start Batch", command=self.start_batch)
        self.start_button.grid(row=0, column=0, padx=(0, 6))
        self.cancel_button = ttk.Button(button_row, text="Cancel", command=self.request_cancel, state="disabled")
        self.cancel_button.grid(row=0, column=1, padx=(0, 6))
        ttk.Button(button_row, text="Quit", command=root.destroy).grid(row=0, column=2)

    def start_batch(self) -> None:
        if self.worker is not None and self.worker.is_alive():
            return
        self.messages = Queue()
        self.cancel_event = Event()
        self.start_button.configure(state="disabled")
        self.cancel_button.configure(state="normal")
        self.status.set("Running batch...")
        self.progress.set("0 of 4")
        self.log.set("Worker started.")
        self.worker = Thread(
            target=batch_worker,
            args=(sample_records(), self.messages, self.cancel_event),
            daemon=False,
        )
        self.worker.start()
        self.root.after(50, self.poll_messages)

    def request_cancel(self) -> None:
        self.cancel_event.set()
        self.status.set("Cancel requested...")

    def poll_messages(self) -> None:
        terminal = False
        for message in drain_messages(self.messages):
            self.progress.set(f"{message.completed} of {message.total}")
            self.log.set(message.detail)
            if message.kind == "progress":
                self.status.set("Running batch...")
            elif message.kind == "error":
                self.status.set("Recoverable item error.")
            elif message.kind in {"done", "cancelled"}:
                self.status.set(message.kind.title())
                terminal = True

        worker_alive = self.worker is not None and self.worker.is_alive()
        if terminal or not worker_alive:
            self.start_button.configure(state="normal")
            self.cancel_button.configure(state="disabled")
            return
        self.root.after(50, self.poll_messages)


class BatchProcessorTests(unittest.TestCase):
    def test_process_record_normalizes_name(self) -> None:
        result = process_record(BatchRecord(" Support Queue ", 3))
        self.assertEqual(result.normalized_name, "support-queue")
        self.assertEqual(result.rows, 3)

    def test_blank_label_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            process_record(BatchRecord("   ", 3))

    def test_non_positive_rows_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            process_record(BatchRecord("Demo", 0))

    def test_worker_reports_done(self) -> None:
        messages: Queue[BatchMessage] = Queue()
        batch_worker([BatchRecord("One", 1), BatchRecord("Two", 2)], messages, Event(), delay_seconds=0)
        drained = drain_messages(messages)
        self.assertEqual(drained[-1].kind, "done")
        self.assertEqual(drained[-1].completed, 2)

    def test_worker_reports_errors_and_continues(self) -> None:
        messages: Queue[BatchMessage] = Queue()
        batch_worker([BatchRecord("Good", 1), BatchRecord("Bad", 0)], messages, Event(), delay_seconds=0)
        kinds = [message.kind for message in drain_messages(messages)]
        self.assertIn("error", kinds)
        self.assertEqual(kinds[-1], "done")

    def test_worker_cancels_before_work(self) -> None:
        messages: Queue[BatchMessage] = Queue()
        cancel_event = Event()
        cancel_event.set()
        batch_worker([BatchRecord("One", 1)], messages, cancel_event, delay_seconds=0)
        drained = drain_messages(messages)
        self.assertEqual(drained[0].kind, "cancelled")
        self.assertEqual(drained[0].completed, 0)


def run_demo() -> None:
    messages: Queue[BatchMessage] = Queue()
    batch_worker(sample_records(), messages, Event(), delay_seconds=0)
    for message in drain_messages(messages):
        print(f"{message.kind}: {message.detail} ({message.completed}/{message.total})")


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(BatchProcessorTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Responsive batch processor UI")
    parser.add_argument("--show", action="store_true", help="open the Tkinter UI")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    args = parser.parse_args()

    if args.test:
        run_tests()
        return

    if not args.show:
        run_demo()
        return

    root = tk.Tk()
    BatchProcessorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()