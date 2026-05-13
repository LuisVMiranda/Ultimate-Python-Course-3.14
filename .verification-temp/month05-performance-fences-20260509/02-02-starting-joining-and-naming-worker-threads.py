from __future__ import annotations

from threading import Lock, Thread, current_thread
from time import sleep


def validate_asset(asset_name: str, log: list[str], log_lock: Lock) -> None:
    """Pretend to validate a local asset name."""
    sleep(0.03)
    is_valid = asset_name.endswith(".txt") and "/" not in asset_name and "\\" not in asset_name
    status = "valid" if is_valid else "needs review"

    with log_lock:
        log.append(f"{current_thread().name}: {asset_name} -> {status}")


def validate_assets(asset_names: list[str]) -> list[str]:
    log: list[str] = []
    log_lock = Lock()
    threads: list[Thread] = []

    for index, asset_name in enumerate(asset_names, start=1):
        thread = Thread(
            target=validate_asset,
            name=f"asset-worker-{index}",
            args=(asset_name, log, log_lock),
        )
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    return sorted(log)


def main() -> None:
    assets = ["intro.txt", "summary.txt", "../private.txt", "diagram.png"]
    for line in validate_assets(assets):
        print(line)


if __name__ == "__main__":
    main()
