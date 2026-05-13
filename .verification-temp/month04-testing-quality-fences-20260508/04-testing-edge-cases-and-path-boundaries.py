from __future__ import annotations

from pathlib import Path

import pytest


def is_inside_root(root: Path, candidate: Path) -> bool:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    return resolved_candidate == resolved_root or resolved_root in resolved_candidate.parents


def safe_child_path(root: Path, user_name: str) -> Path:
    if not user_name.strip():
        raise ValueError("file name is required")
    if Path(user_name).name != user_name:
        raise ValueError("file name must not contain path separators")

    candidate = root / user_name
    if not is_inside_root(root, candidate):
        raise ValueError("file path escapes the allowed folder")
    return candidate


def extension_bucket(path: Path) -> str:
    if path.is_dir():
        return "folders"
    if path.name.startswith("."):
        return "hidden"
    suffix = path.suffix.lower().lstrip(".")
    if not suffix:
        return "no-extension"
    return suffix


def test_safe_child_accepts_plain_filename(tmp_path: Path) -> None:
    assert safe_child_path(tmp_path, "report.txt") == tmp_path / "report.txt"


@pytest.mark.parametrize(
    "user_name",
    ["../outside.txt", "nested/report.txt", r"nested\report.txt"],
    ids=["parent traversal", "posix separator", "windows separator"],
)
def test_safe_child_rejects_path_segments(tmp_path: Path, user_name: str) -> None:
    with pytest.raises(ValueError, match="file name must not contain path separators"):
        safe_child_path(tmp_path, user_name)


def test_safe_child_rejects_blank_name(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="file name is required"):
        safe_child_path(tmp_path, " ")


def test_is_inside_root_detects_escape(tmp_path: Path) -> None:
    outside = tmp_path.parent / "outside.txt"

    assert is_inside_root(tmp_path, tmp_path / "safe.txt") is True
    assert is_inside_root(tmp_path, outside) is False


def test_extension_bucket_handles_common_edge_cases(tmp_path: Path) -> None:
    folder = tmp_path / "folder"
    folder.mkdir()
    hidden = tmp_path / ".env"
    hidden.write_text("fake=true\n", encoding="utf-8")
    plain = tmp_path / "README"
    plain.write_text("notes\n", encoding="utf-8")
    csv_file = tmp_path / "Tickets.CSV"
    csv_file.write_text("ticket_id\n", encoding="utf-8")

    assert extension_bucket(folder) == "folders"
    assert extension_bucket(hidden) == "hidden"
    assert extension_bucket(plain) == "no-extension"
    assert extension_bucket(csv_file) == "csv"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))