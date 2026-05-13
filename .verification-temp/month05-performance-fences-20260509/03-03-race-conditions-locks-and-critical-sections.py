from __future__ import annotations

from dataclasses import dataclass, field
from threading import Lock, Thread
from time import sleep


@dataclass
class ProgressCounter:
    processed: int = 0
    failed: int = 0
    _lock: Lock = field(default_factory=Lock)

    def record_processed(self) -> None:
        with self._lock:
            self.processed += 1

    def record_failed(self) -> None:
        with self._lock:
            self.failed += 1


def process_file(file_name: str, counter: ProgressCounter) -> None:
    """Pretend to process one local file."""
    sleep(0.01)
    if file_name.endswith(".csv"):
        counter.record_processed()
    else:
        counter.record_failed()


def run_workers(file_names: list[str]) -> ProgressCounter:
    counter = ProgressCounter()
    threads = [Thread(target=process_file, args=(name, counter)) for name in file_names]

    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    return counter


def main() -> None:
    files = ["orders.csv", "customers.csv", "notes.txt", "refunds.csv"]
    counter = run_workers(files)
    print(f"processed={counter.processed}")
    print(f"failed={counter.failed}")


if __name__ == "__main__":
    main()
