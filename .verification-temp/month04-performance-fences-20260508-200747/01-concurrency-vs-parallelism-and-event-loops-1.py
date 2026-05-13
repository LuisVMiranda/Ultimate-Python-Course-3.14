from __future__ import annotations

import asyncio
from time import perf_counter


async def check_service(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"{name}: ready after {delay:.1f}s"


async def run_sequentially() -> list[str]:
    results: list[str] = []
    for name, delay in [("billing", 0.1), ("search", 0.2), ("support", 0.1)]:
        results.append(await check_service(name, delay))
    return results


async def run_concurrently() -> list[str]:
    return await asyncio.gather(
        check_service("billing", 0.1),
        check_service("search", 0.2),
        check_service("support", 0.1),
    )


async def main() -> None:
    started = perf_counter()
    sequential = await run_sequentially()
    sequential_seconds = perf_counter() - started

    started = perf_counter()
    concurrent = await run_concurrently()
    concurrent_seconds = perf_counter() - started

    print("Sequential:")
    print("\n".join(sequential))
    print(f"Seconds: {sequential_seconds:.2f}")

    print("\nConcurrent:")
    print("\n".join(concurrent))
    print(f"Seconds: {concurrent_seconds:.2f}")


if __name__ == "__main__":
    asyncio.run(main())
