from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pytest


@dataclass(frozen=True)
class ChecklistItem:
    code: str
    title: str
    severity: str
    owner: str
    done: bool


def normalize_severity(raw_severity: str) -> str:
    cleaned = raw_severity.strip().title()
    if cleaned not in {"Low", "Normal", "High"}:
        raise ValueError("severity must be Low, Normal, or High")
    return cleaned


def build_item(code: str, title: str, severity: str, owner: str, done: bool) -> ChecklistItem:
    clean_code = code.strip().upper()
    clean_title = title.strip()
    clean_owner = owner.strip()
    if not clean_code:
        raise ValueError("code is required")
    if not clean_title:
        raise ValueError("title is required")
    if not clean_owner:
        raise ValueError("owner is required")
    return ChecklistItem(
        code=clean_code,
        title=clean_title,
        severity=normalize_severity(severity),
        owner=clean_owner,
        done=done,
    )


def needs_review(item: ChecklistItem) -> bool:
    strict_mode = os.environ.get("CHECKLIST_STRICT_MODE", "off").strip().lower() == "on"
    if item.severity == "High" and not item.done:
        return True
    if strict_mode and item.severity == "Normal" and not item.done:
        return True
    return False


def format_item(item: ChecklistItem) -> str:
    marker = "done" if item.done else "open"
    return f"{item.code} | {item.severity} | {marker} | {item.title} | owner: {item.owner}"


def write_review_report(folder: Path, items: list[ChecklistItem]) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    report_path = folder / "checklist-review.txt"
    review_lines = [format_item(item) for item in items if needs_review(item)]
    if not review_lines:
        review_lines = ["No checklist items need review."]
    report_path.write_text("\n".join(review_lines) + "\n", encoding="utf-8")
    return report_path


def print_review_summary(report_path: Path) -> None:
    line_count = len(report_path.read_text(encoding="utf-8").splitlines())
    print(f"Checklist review written to {report_path.name}: {line_count} line(s)")


@pytest.fixture
def make_item() -> Callable[..., ChecklistItem]:
    def factory(
        code: str = "CHK-1",
        title: str = "Confirm backup settings",
        severity: str = "High",
        owner: str = "Training Team",
        done: bool = False,
    ) -> ChecklistItem:
        return build_item(code, title, severity, owner, done)

    return factory


@pytest.mark.parametrize(
    "raw_severity, expected",
    [("low", "Low"), (" NORMAL ", "Normal"), ("High", "High")],
    ids=["low", "normal with spaces", "high"],
)
def test_normalizes_supported_severities(raw_severity: str, expected: str) -> None:
    assert normalize_severity(raw_severity) == expected


@pytest.mark.parametrize(
    "code, title, owner, message",
    [
        (" ", "Title", "Owner", "code is required"),
        ("CHK-2", " ", "Owner", "title is required"),
        ("CHK-3", "Title", " ", "owner is required"),
    ],
    ids=["blank code", "blank title", "blank owner"],
)
def test_rejects_missing_required_fields(
    code: str,
    title: str,
    owner: str,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        build_item(code, title, "Normal", owner, False)


def test_high_open_item_needs_review(make_item: Callable[..., ChecklistItem]) -> None:
    item = make_item(severity="High", done=False)

    assert needs_review(item) is True


def test_normal_open_item_uses_strict_mode(
    make_item: Callable[..., ChecklistItem],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    item = make_item(severity="Normal", done=False)
    monkeypatch.setenv("CHECKLIST_STRICT_MODE", "on")

    assert needs_review(item) is True


def test_done_item_does_not_need_review_even_in_strict_mode(
    make_item: Callable[..., ChecklistItem],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    item = make_item(severity="High", done=True)
    monkeypatch.setenv("CHECKLIST_STRICT_MODE", "on")

    assert needs_review(item) is False


def test_writes_review_report_under_tmp_path(
    tmp_path: Path,
    make_item: Callable[..., ChecklistItem],
) -> None:
    report_path = write_review_report(
        tmp_path / "reports",
        [make_item(code="chk-2"), make_item(code="chk-1", done=True)],
    )

    assert report_path.parent == tmp_path / "reports"
    assert report_path.read_text(encoding="utf-8").splitlines() == [
        "CHK-2 | High | open | Confirm backup settings | owner: Training Team"
    ]


def test_prints_summary_without_full_temporary_path(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    make_item: Callable[..., ChecklistItem],
) -> None:
    report_path = write_review_report(tmp_path, [make_item()])

    print_review_summary(report_path)
    captured = capsys.readouterr()

    assert "checklist-review.txt" in captured.out
    assert str(tmp_path) not in captured.out


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))