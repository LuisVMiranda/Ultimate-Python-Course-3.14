from __future__ import annotations

import sys
from unittest.mock import patch

import pytest


def fetch_remote_total(queue_name: str) -> int:
    raise RuntimeError("real network call disabled in tests")


def build_queue_report(queue_name: str) -> str:
    if not queue_name.strip():
        raise ValueError("queue_name is required")
    total = fetch_remote_total(queue_name)
    return f"{queue_name}: {total} open ticket(s)"


def test_patches_the_name_used_by_build_queue_report() -> None:
    current_module = sys.modules[__name__]

    with patch.object(current_module, "fetch_remote_total", return_value=12) as fake_fetch:
        report = build_queue_report("priority")

    assert report == "priority: 12 open ticket(s)"
    fake_fetch.assert_called_once_with("priority")


def test_validation_happens_before_patched_boundary() -> None:
    current_module = sys.modules[__name__]

    with patch.object(current_module, "fetch_remote_total", return_value=12) as fake_fetch:
        with pytest.raises(ValueError, match="required"):
            build_queue_report("   ")

    fake_fetch.assert_not_called()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
