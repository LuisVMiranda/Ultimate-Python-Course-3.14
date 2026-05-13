from __future__ import annotations


def constant_work_count(size: int) -> int:
    validate_size(size)
    return 1 if size > 0 else 0


def linear_work_count(size: int) -> int:
    validate_size(size)
    return size


def pairwise_work_count(size: int) -> int:
    validate_size(size)
    return size * size


def halving_work_count(size: int) -> int:
    validate_size(size)
    steps = 0
    remaining = max(size, 1)
    while remaining > 1:
        remaining //= 2
        steps += 1
    return steps


def validate_size(size: int) -> None:
    if size < 0:
        raise ValueError("size must not be negative")


def build_table(sizes: list[int]) -> list[dict[str, int]]:
    return [
        {
            "size": size,
            "constant": constant_work_count(size),
            "logarithmic": halving_work_count(size),
            "linear": linear_work_count(size),
            "quadratic": pairwise_work_count(size),
        }
        for size in sizes
    ]


def main() -> None:
    for row in build_table([1, 10, 100, 1_000]):
        print(row)


if __name__ == "__main__":
    main()
