from __future__ import annotations

from pathlib import Path

import pytest


def build_report_lines(ticket_codes: list[str]) -> list[str]:
    if not ticket_codes:
        return ["No tickets need review."]
    return [f"- {code}" for code in sorted(ticket_codes)]


def write_review_report(folder: Path, ticket_codes: list[str]) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    report_path = folder / "review-report.txt"
    lines = ["Support tickets needing review:", *build_report_lines(ticket_codes)]
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def print_report_summary(report_path: Path) -> None:
    line_count = len(report_path.read_text(encoding="utf-8").splitlines())
    print(f"Report ready: {report_path.name} ({line_count} lines)")


def test_writes_report_inside_tmp_path(tmp_path: Path) -> None:
    report_path = write_review_report(tmp_path / "reports", ["TICKET-2", "TICKET-1"])

    assert report_path.parent == tmp_path / "reports"
    assert report_path.name == "review-report.txt"
    assert report_path.read_text(encoding="utf-8").splitlines() == [
        "Support tickets needing review:",
        "- TICKET-1",
        "- TICKET-2",
    ]


def test_empty_report_uses_safe_message(tmp_path: Path) -> None:
    report_path = write_review_report(tmp_path, [])

    assert "No tickets need review." in report_path.read_text(encoding="utf-8")


def test_prints_summary_without_private_path(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    report_path = write_review_report(tmp_path, ["TICKET-9"])

    print_report_summary(report_path)
    captured = capsys.readouterr()

    assert "review-report.txt" in captured.out
    assert str(tmp_path) not in captured.out


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))