# Office Automation Boundaries And File Formats

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain common office file formats in plain language.
- Choose the safest output format for a small automation task.
- Identify privacy and overwrite risks in document workflows.
- Classify office files with Python before deciding how to process them.
- Design an automation boundary that keeps originals separate from generated outputs.

## 🧠 Layman Explanation

Office automation is like preparing a folder for a coworker. Some files are meant for editing, some are meant for reading, some are evidence, and some are only delivery packages. If you treat every file the same way, you can accidentally damage the original work or send private information to the wrong place.

> Key mental model: office automation should copy, summarize, and package evidence; it should not silently rewrite the human-owned source files.

## 🌍 Why This Matters

In real jobs, Python is often used to prepare weekly reports, clean spreadsheet exports, check invoice PDFs, generate manager summaries, and package files for review. These workflows can save hours, but they also carry risk:

- spreadsheets may contain names, emails, salaries, or customer notes;
- PDFs may be scanned images where text extraction is incomplete;
- Word documents may be manually edited after automation runs;
- ZIP archives may leak absolute local paths if built carelessly;
- generated reports can become "official" even when the input data was incomplete.

Professional automation keeps a clear line between **source files**, **generated files**, and **handoff files**.

## 📚 Concept Walkthrough

| Format | Plain Meaning | Good Use | Main Risk |
|---|---|---|---|
| CSV | Plain text table | Exports, imports, simple spreadsheet handoff | Loses formatting and formulas |
| XLSX | Excel workbook | Analyst-friendly tables, formulas, multiple sheets | Easy to overwrite or misread formulas |
| PDF | Fixed-layout document | Evidence, invoices, final reports | Text extraction can be unreliable |
| DOCX | Word document | Narrative reports and editable summaries | Human edits can drift from source data |
| HTML | Browser-readable page | Print-ready summaries and internal review | Must escape text to prevent markup injection |
| ZIP | Package of files | Handoff bundle with manifest | Archive paths can leak or overwrite if unsafe |

## 💻 Code Example

This example classifies office files and rejects paths outside a chosen workspace. It does not open the documents yet. A professional script usually starts by identifying what it is about to touch.

```python
from pathlib import Path


OFFICE_KINDS = {
    ".csv": "spreadsheet-text",
    ".xlsx": "excel-workbook",
    ".pdf": "pdf-document",
    ".docx": "word-document",
    ".html": "html-report",
    ".zip": "handoff-archive",
}


def resolve_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError(f"Refusing path outside workspace: {candidate}")
    return resolved


def classify_office_file(path: Path) -> str:
    return OFFICE_KINDS.get(path.suffix.lower(), "unsupported")


def build_file_inventory(workspace: Path, names: list[str]) -> list[dict[str, str]]:
    inventory: list[dict[str, str]] = []
    for name in names:
        path = resolve_inside_workspace(workspace, workspace / name)
        kind = classify_office_file(path)
        inventory.append({"name": path.name, "kind": kind})
    return inventory


if __name__ == "__main__":
    workspace = Path.cwd()
    files = ["sales.xlsx", "invoice.pdf", "summary.docx", "notes.txt"]
    for item in build_file_inventory(workspace, files):
        print(f"{item['name']}: {item['kind']}")
```

## ⚠️ Common Mistakes

- Treating a PDF like a guaranteed plain-text file.
- Opening and saving an Excel workbook in place before validation finishes.
- Putting full local paths in reports or ZIP archives.
- Letting user-supplied file names decide where outputs are written.
- Logging document text that may contain private information.

## 💡 Reminder

Separate original inputs from generated outputs before writing code that modifies or packages office files.

## 🧼 Clean-Code Lens

- Use one function to validate workspace boundaries.
- Use one function to classify file type.
- Keep file discovery separate from file processing.
- Store generated files under a dedicated output folder.
- Write manifests that record what was created without exposing private content.

## 🧪 Practice Tasks

1. Add `.ods` and `.txt` to the classifier with clear labels.
2. Modify the inventory so unsupported files are counted separately.
3. Add a `role` field such as `source`, `generated`, or `handoff`.
4. Write a short review checklist for a report pack before it is sent.

## ✅ Knowledge Check

1. Why should an automation script avoid rewriting original office files by default?
2. What is one reason PDF text extraction may be unreliable?
3. Why should ZIP entries use relative names instead of absolute local paths?
4. What is the difference between CSV and XLSX from an automation perspective?
5. Which function in the example protects the workspace boundary?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: human-owned source, accidental overwrite, audit trail
END

CHECK 2
BEGIN
  CONSIDER: scanned image, layout, missing text layer
END

CHECK 3
BEGIN
  CONSIDER: privacy, portability, extraction safety
END

CHECK 4
BEGIN
  CONSIDER: plain table versus workbook features
END

CHECK 5
BEGIN
  CONSIDER: resolve_inside_workspace, resolved root, parent check
END
```

## 🔗 Resources

- [Official Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 csv documentation](https://docs.python.org/3.14/library/csv.html)
- [Official Python 3.14 zipfile documentation](https://docs.python.org/3.14/library/zipfile.html)
- [openpyxl official tutorial](https://openpyxl.readthedocs.io/en/3.1/tutorial.html)
- [pypdf official text extraction guide](https://pypdf.readthedocs.io/en/6.1.1/user/extract-text.html)
- [python-docx official quickstart](https://python-docx.readthedocs.io/en/latest/user/quickstart.html)

## 🧭 Takeaways

- Office automation begins with boundaries, not file writing.
- Different document formats are useful for different kinds of handoff.
- Generated report packs should be reviewable, reproducible, and privacy-aware.

