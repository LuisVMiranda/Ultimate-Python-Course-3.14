from __future__ import annotations

import json
import unittest
import zipfile
from dataclasses import dataclass
from hashlib import sha256
from html import escape
from pathlib import Path

from docx import Document
from openpyxl import Workbook, load_workbook
from pypdf import PdfReader, PdfWriter


@dataclass(frozen=True)
class OfficeMetric:
    team: str
    closed_items: int
    open_items: int
    risk_note: str


def safe_output_folder(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def file_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def build_workbook(metrics: list[OfficeMetric], path: Path) -> Path:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Office Metrics"
    sheet.append(["Team", "Closed Items", "Open Items", "Risk Note"])
    for metric in metrics:
        sheet.append([metric.team, metric.closed_items, metric.open_items, metric.risk_note])
    workbook.save(path)
    return path


def build_docx_summary(metrics: list[OfficeMetric], path: Path) -> Path:
    document = Document()
    document.add_heading("Office Report Pack", level=1)
    document.add_paragraph("Review status: generated from validated synthetic training data.")
    for metric in metrics:
        document.add_paragraph(
            f"{metric.team}: {metric.closed_items} closed, {metric.open_items} open."
        )
    document.add_paragraph("Privacy note: review real private data before external sharing.")
    document.save(path)
    return path


def build_pdf_evidence(path: Path) -> Path:
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=200)
    writer.add_metadata({"/Title": "Office Report Evidence"})
    with path.open("wb") as file:
        writer.write(file)
    return path


def build_html_summary(metrics: list[OfficeMetric], path: Path) -> Path:
    items = "\n".join(
        f"<li>{escape(metric.team)}: {metric.closed_items} closed, "
        f"{metric.open_items} open, risk: {escape(metric.risk_note)}</li>"
        for metric in metrics
    )
    page = f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Office Report Pack</title></head>
<body>
  <h1>Office Report Pack</h1>
  <ul>
{items}
  </ul>
  <p>Review private details before external sharing.</p>
</body>
</html>
"""
    path.write_text(page, encoding="utf-8", newline="\n")
    return path


def write_manifest(files: list[Path], metrics: list[OfficeMetric], path: Path) -> Path:
    evidence = []
    for file_path in files:
        record = {
            "name": file_path.name,
            "sha256": file_hash(file_path),
            "size_bytes": file_path.stat().st_size,
        }
        if file_path.suffix.lower() == ".pdf":
            record["pdf_pages"] = len(PdfReader(file_path).pages)
        evidence.append(record)

    manifest = {
        "record_count": len(metrics),
        "files": evidence,
        "warnings": ["Human review required before external sharing."],
    }
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8", newline="\n")
    return path


def build_archive(files: list[Path], archive_path: Path) -> Path:
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in files:
            archive.write(file_path, arcname=file_path.name)
    return archive_path


def build_report_pack(metrics: list[OfficeMetric], output_folder: Path) -> dict[str, Path]:
    folder = safe_output_folder(output_folder)
    created = [
        build_workbook(metrics, folder / "office-metrics.xlsx"),
        build_docx_summary(metrics, folder / "manager-summary.docx"),
        build_pdf_evidence(folder / "evidence.pdf"),
        build_html_summary(metrics, folder / "summary.html"),
    ]
    manifest = write_manifest(created, metrics, folder / "manifest.json")
    archive = build_archive(created + [manifest], folder / "office-report-pack.zip")
    return {
        "workbook": created[0],
        "docx": created[1],
        "pdf": created[2],
        "html": created[3],
        "manifest": manifest,
        "archive": archive,
    }


class OfficeReportPackTests(unittest.TestCase):
    def test_report_pack_outputs_are_reviewable(self) -> None:
        metrics = [
            OfficeMetric("Support", 42, 5, "Backlog spike <review>"),
            OfficeMetric("Operations", 31, 3, "Vendor delay"),
        ]
        output = Path("generated-office-output") / "capstone"
        paths = build_report_pack(metrics, output)

        workbook = load_workbook(paths["workbook"], read_only=True)
        self.assertEqual(workbook["Office Metrics"]["A1"].value, "Team")

        document = Document(paths["docx"])
        doc_text = "\n".join(paragraph.text for paragraph in document.paragraphs)
        self.assertIn("Office Report Pack", doc_text)

        self.assertEqual(len(PdfReader(paths["pdf"]).pages), 1)
        self.assertIn("&lt;review&gt;", paths["html"].read_text(encoding="utf-8"))

        manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
        self.assertEqual(manifest["record_count"], 2)
        self.assertEqual(len(manifest["files"]), 4)

        with zipfile.ZipFile(paths["archive"]) as archive:
            names = set(archive.namelist())
        self.assertEqual(
            names,
            {
                "office-metrics.xlsx",
                "manager-summary.docx",
                "evidence.pdf",
                "summary.html",
                "manifest.json",
            },
        )


if __name__ == "__main__":
    unittest.main()