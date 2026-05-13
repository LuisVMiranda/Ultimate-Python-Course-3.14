import argparse
import tkinter as tk
from collections import deque
from dataclasses import dataclass, field
from tkinter import ttk


@dataclass
class ScheduledBatch:
    pending: deque[str]
    processed: list[str] = field(default_factory=list)
    cancelled: bool = False

    def step(self, limit: int) -> str:
        if limit < 1:
            raise ValueError("limit must be at least 1.")
        if self.cancelled:
            return "cancelled"
        for _ in range(limit):
            if not self.pending:
                return "done"
            item = self.pending.popleft()
            self.processed.append(item.strip().upper())
        return "running"

    def progress_text(self) -> str:
        total = len(self.pending) + len(self.processed)
        return f"{len(self.processed)} of {total} processed"


class ScheduledBatchApp:
    def __init__(self, root: tk.Tk, task: ScheduledBatch) -> None:
        self.root = root
        self.task = task
        self.status = tk.StringVar(value=task.progress_text())

        root.title("Scheduled Batch Demo")
        frame = ttk.Frame(root, padding=12)
        frame.grid(sticky="nsew")

        ttk.Label(frame, textvariable=self.status).grid(row=0, column=0, columnspan=3, sticky="w")
        ttk.Button(frame, text="Start", command=self.run_next_step).grid(row=1, column=0, padx=4)
        ttk.Button(frame, text="Cancel", command=self.cancel).grid(row=1, column=1, padx=4)
        ttk.Button(frame, text="Quit", command=root.destroy).grid(row=1, column=2, padx=4)

    def run_next_step(self) -> None:
        state = self.task.step(limit=2)
        self.status.set(f"{self.task.progress_text()} ({state})")
        if state == "running":
            self.root.after(100, self.run_next_step)

    def cancel(self) -> None:
        self.task.cancelled = True
        self.status.set(f"{self.task.progress_text()} (cancel requested)")


def build_sample_task() -> ScheduledBatch:
    return ScheduledBatch(deque(["alpha.csv", "beta.csv", "gamma.csv", "delta.csv", "epsilon.csv"]))


def run_demo() -> None:
    task = build_sample_task()
    while task.step(limit=2) == "running":
        print(task.progress_text())
    print(task.progress_text())
    print(task.processed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scheduled batch demo")
    parser.add_argument("--show", action="store_true", help="open the Tkinter demo")
    args = parser.parse_args()

    if not args.show:
        run_demo()
        return

    root = tk.Tk()
    ScheduledBatchApp(root, build_sample_task())
    root.mainloop()


if __name__ == "__main__":
    main()