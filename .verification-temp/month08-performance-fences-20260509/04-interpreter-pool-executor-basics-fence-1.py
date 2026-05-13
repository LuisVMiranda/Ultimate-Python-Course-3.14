from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256


DigestResult = tuple[str, str, int]


def repeated_digest(label_and_text: tuple[str, str], rounds: int = 2_000) -> DigestResult:
    label, text = label_and_text
    payload = text.encode("utf-8")
    for _ in range(rounds):
        payload = sha256(payload).digest()
    return label, payload.hex()[:12], rounds


def get_executor_class() -> tuple[type[ThreadPoolExecutor], str]:
    try:
        from concurrent.futures import InterpreterPoolExecutor
    except ImportError:
        return ThreadPoolExecutor, "ThreadPoolExecutor fallback"
    return InterpreterPoolExecutor, "InterpreterPoolExecutor"


def run_digest_jobs(items: tuple[tuple[str, str], ...]) -> list[DigestResult]:
    executor_class, executor_name = get_executor_class()
    print(f"Using {executor_name}")
    with executor_class(max_workers=2) as executor:
        return list(executor.map(repeated_digest, items))


def main() -> None:
    items = (
        ("billing", "refund queue audit"),
        ("support", "priority message review"),
        ("search", "index freshness check"),
    )
    for result in run_digest_jobs(items):
        label, digest_prefix, rounds = result
        print({"label": label, "digest_prefix": digest_prefix, "rounds": rounds})


if __name__ == "__main__":
    main()