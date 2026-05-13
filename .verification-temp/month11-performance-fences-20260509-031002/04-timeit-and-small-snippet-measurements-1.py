from __future__ import annotations

import timeit


def compare_membership() -> None:
    setup = """
allowed_list = [f"ROLE-{number}" for number in range(100)]
allowed_set = set(allowed_list)
target = "ROLE-77"
"""
    list_timer = timeit.Timer("target in allowed_list", setup=setup)
    set_timer = timeit.Timer("target in allowed_set", setup=setup)

    loops, _ = list_timer.autorange()
    list_samples = list_timer.repeat(repeat=5, number=loops)
    set_samples = set_timer.repeat(repeat=5, number=loops)

    print(f"loops per repeat: {loops}")
    print(f"list membership best: {min(list_samples) / loops:.12f} seconds per check")
    print(f"set membership best:  {min(set_samples) / loops:.12f} seconds per check")
    print("Limit: this compares one small snippet, not the whole authorization design.")


if __name__ == "__main__":
    compare_membership()
