from html import escape
from pathlib import Path
from docx import Document


def build_manager_docx(summary: dict[str, object], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    document.add_heading("Weekly Office Summary", level=1)
    document.add_paragraph(f"Team: {summary['team']}")
    document.add_paragraph(f"Open items: {summary['open_items']}")
    document.add_paragraph(f"Main risk: {summary['main_risk']}")
    document.add_paragraph("Review note: verify private details before sending outside the team.")
    document.save(path)
    return path


def build_print_ready_html(summary: dict[str, object], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Weekly Office Summary</title>
</head>
<body>
  <h1>Weekly Office Summary</h1>
  <p><strong>Team:</strong> {escape(str(summary['team']))}</p>
  <p><strong>Open items:</strong> {escape(str(summary['open_items']))}</p>
  <p><strong>Main risk:</strong> {escape(str(summary['main_risk']))}</p>
  <p><em>Review private details before sharing externally.</em></p>
</body>
</html>
"""
    path.write_text(html, encoding="utf-8", newline="\n")
    return path


if __name__ == "__main__":
    report = {
        "team": "Operations",
        "open_items": 7,
        "main_risk": "Delayed vendor response <needs review>",
    }
    output = Path("generated-office-output")
    print(build_manager_docx(report, output / "manager-summary.docx").name)
    print(build_print_ready_html(report, output / "manager-summary.html").name)