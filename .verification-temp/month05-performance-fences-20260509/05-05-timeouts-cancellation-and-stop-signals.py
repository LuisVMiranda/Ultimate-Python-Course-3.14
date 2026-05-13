from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor, TimeoutError
from threading import Event
from time import sleep


def download_in_chunks(name: str, chunk_count: int, stop_event: Event) -> str:
    downloaded = 0
    for _ in range(chunk_count):
        if stop_event.is_set():
            return f"{name}: stopped after {downloaded} chunks"
        sleep(0.02)
        downloaded += 1
    return f"{name}: complete with {downloaded} chunks"


def collect_with_timeout() -> list[str]:
    stop_event = Event()
    results: list[str] = []

    with ThreadPoolExecutor(max_workers=2, thread_name_prefix="chunk") as pool:
        futures: list[Future[str]] = [
            pool.submit(download_in_chunks, "guide-a", 2, stop_event),
            pool.submit(download_in_chunks, "guide-b", 10, stop_event),
        ]

        for future in futures:
            try:
                results.append(future.result(timeout=0.08))
            except TimeoutError:
                stop_event.set()
                results.append("timeout: requested workers to stop")

    return results


def main() -> None:
    for line in collect_with_timeout():
        print(line)


if __name__ == "__main__":
    main()
