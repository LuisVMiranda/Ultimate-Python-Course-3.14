from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, sleep


def fetch_status(service_name: str, delay_seconds: float) -> str:
    """Pretend to wait for a slow service status check."""
    sleep(delay_seconds)
    return f"{service_name}: ok after {delay_seconds:.2f}s"


def check_services_sequentially(services: dict[str, float]) -> list[str]:
    results: list[str] = []
    for name, delay in services.items():
        results.append(fetch_status(name, delay))
    return results


def check_services_with_threads(services: dict[str, float]) -> list[str]:
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="status") as pool:
        return list(pool.map(lambda item: fetch_status(*item), services.items()))


def main() -> None:
    services = {
        "billing": 0.10,
        "inventory": 0.12,
        "support": 0.08,
    }

    start = perf_counter()
    sequential = check_services_sequentially(services)
    sequential_seconds = perf_counter() - start

    start = perf_counter()
    threaded = check_services_with_threads(services)
    threaded_seconds = perf_counter() - start

    print("Sequential results:")
    print("\n".join(sequential))
    print(f"Sequential time: {sequential_seconds:.3f}s")

    print("\nThreaded results:")
    print("\n".join(threaded))
    print(f"Threaded time: {threaded_seconds:.3f}s")


if __name__ == "__main__":
    main()
