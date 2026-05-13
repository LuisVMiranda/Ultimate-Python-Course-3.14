# Office Report Pack Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a multi-file office report pack from clean records.
- Generate XLSX, DOCX, PDF evidence, HTML, JSON, and ZIP outputs.
- Record file hashes and row counts in a manifest.
- Test generated office files before handoff.
- Explain the security and privacy boundaries around report packs.

## 🧠 Layman Explanation

A report pack is a folder of related evidence. The spreadsheet gives analysts details, the document gives managers a story, the PDF evidence proves a reviewed attachment exists, the HTML page gives a quick browser view, and the manifest tells everyone what was generated.

> Key mental model: a report pack is not just files; it is a reviewable promise about what data was used and what outputs were created.

## 🌍 Why This Matters

Office automation becomes valuable when it produces a complete handoff, not just one file. In a real operations team, a report pack might be attached to a ticket, stored for audit, or sent to another department. That means the script needs to care about:

- predictable file names;
- no accidental overwrite of source files;
- private data minimization;
- clear warnings;
- portable ZIP paths;
- tests that inspect the generated artifacts.

The capstone keeps the dataset synthetic and small, but the architecture matches professional internal tooling.

## 📚 Concept Walkthrough

| Pack Component | Purpose | Verification |
|---|---|---|
| XLSX workbook | Analyst-friendly table | Reopen workbook and inspect headers. |
| DOCX summary | Manager-readable narrative | Reopen document and check key paragraphs. |
| PDF evidence | Fixed evidence attachment | Check page count and hash. |
| HTML summary | Print-ready browser review | Check escaped text and expected heading. |
| JSON manifest | Traceability record | Check hashes, counts, and warnings. |
| ZIP archive | Handoff bundle | Check relative entry names and required files. |

## 💻 Code Example

This capstone uses third-party libraries for actual Office and PDF files, while Python's standard library handles paths, HTML escaping, JSON, hashing, ZIP packaging, and tests.

```python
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
```

## ⚠️ Common Mistakes

- Packaging files before verifying they were created correctly.
- Putting absolute local paths into ZIP entries.
- Storing private notes in the manifest when file names and hashes are enough.
- Treating a generated DOCX or PDF as approved without human review.
- Writing a capstone that works once but cannot be safely rerun or tested.

## 💡 Reminder

A report pack is only professional when another person can review what it contains, where it came from, and whether it is safe to share.

## 🧼 Clean-Code Lens

- Use data classes for clean input records.
- Use one function per output artifact.
- Use hashes for traceability.
- Use JSON manifests for machine-readable evidence.
- Use tests that reopen generated office files.
- Keep archive entries relative and predictable.

## 🧪 Practice Tasks

1. Add a second worksheet that summarizes total closed and open items.
2. Add a warning when any team has more open than closed items.
3. Add an `allow_overwrite` parameter and refuse existing output files by default.
4. Add a `reviewed_by` field to the manifest without placing it in file names.
5. Add a test that confirms the ZIP archive does not contain path separators.

## ✅ Knowledge Check

1. Why does the capstone reopen generated files in tests?
2. What does the manifest provide that the ZIP archive alone does not?
3. Why does the HTML summary escape the risk note?
4. Why should archive entries use `file_path.name` instead of the full path?
5. Which parts of the capstone need human review before external sharing?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: verify artifact, catch generation errors, reviewer trust
END

CHECK 2
BEGIN
  CONSIDER: hashes, counts, warnings, traceability
END

CHECK 3
BEGIN
  CONSIDER: markup injection, user-controlled text, browser output
END

CHECK 4
BEGIN
  CONSIDER: privacy, portability, safe extraction
END

CHECK 5
BEGIN
  CONSIDER: document content, PDF evidence, private data, final sharing
END
```

## 🔗 Resources

- [Official Python 3.14 json documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 zipfile documentation](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [openpyxl official tutorial](https://openpyxl.readthedocs.io/en/3.1/tutorial.html)
- [pypdf official text extraction guide](https://pypdf.readthedocs.io/en/6.1.1/user/extract-text.html)
- [python-docx official quickstart](https://python-docx.readthedocs.io/en/latest/user/quickstart.html)

## 🧭 Takeaways

- Professional office automation creates reviewable handoff packages, not mystery files.
- Tests should inspect generated artifacts, manifests, and archive contents.
- Privacy, traceability, and human review are part of the technical design.

