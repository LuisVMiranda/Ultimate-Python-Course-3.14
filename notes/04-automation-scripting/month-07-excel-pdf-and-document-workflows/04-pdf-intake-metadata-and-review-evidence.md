# PDF Intake, Metadata, And Review Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why PDFs are evidence files, not simple tables.
- Inspect PDF page counts and metadata with `pypdf`.
- Create a small review record without logging full document text.
- Describe why PDF text extraction needs human review.
- Add privacy-aware evidence checks to an office automation workflow.

## 🧠 Layman Explanation

A PDF is like a printed page saved inside a file. It might contain selectable text, scanned images, form fields, signatures, or layout tricks. Python can inspect parts of it, but a script should not pretend every PDF is clean structured data.

> Key mental model: treat PDF automation as evidence review first and data extraction second.

## 🌍 Why This Matters

Invoices, contracts, receipts, shipping labels, and compliance reports are often PDFs. Teams may ask for automation such as "check that every invoice PDF exists" or "summarize the pages in this folder." Those are good tasks. More risky tasks include "extract all contract obligations" or "read all invoice amounts" without review, because PDF text extraction may miss layout, scanned text, or handwritten information.

Professional scripts can still help by creating an evidence log:

- file name;
- page count;
- selected metadata;
- hash for integrity;
- review status;
- warning notes.

## 📚 Concept Walkthrough

| PDF Task | Safer Automation Level | Review Need |
|---|---|---|
| Count pages | Low risk | Useful for completeness checks. |
| Read metadata | Low to medium risk | Metadata may be missing or misleading. |
| Extract text | Medium to high risk | Needs layout and accuracy review. |
| Extract money or legal obligations | High risk | Requires human validation. |
| Store full text in logs | Usually unsafe | Can leak private content. |

## 💻 Code Example

This example creates a tiny sample PDF, reads its page count and metadata, and stores only safe evidence fields.

```python
from hashlib import sha256
from pathlib import Path
from pypdf import PdfReader, PdfWriter


def create_sample_pdf(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=200)
    writer.add_metadata({
        "/Title": "Weekly Evidence Packet",
        "/Producer": "Python office automation lesson",
    })
    with path.open("wb") as file:
        writer.write(file)


def inspect_pdf(path: Path) -> dict[str, object]:
    digest = sha256(path.read_bytes()).hexdigest()
    reader = PdfReader(path)
    metadata = reader.metadata or {}
    title = metadata.get("/Title", "Untitled")
    return {
        "file_name": path.name,
        "sha256": digest,
        "page_count": len(reader.pages),
        "title": str(title),
        "needs_human_review": True,
    }


if __name__ == "__main__":
    pdf_path = Path("generated-office-output") / "evidence.pdf"
    create_sample_pdf(pdf_path)
    print(inspect_pdf(pdf_path))
```

## ⚠️ Common Mistakes

- Assuming a PDF has clean selectable text.
- Treating extracted PDF text as legally or financially final without review.
- Logging full PDF text to console, JSON, or monitoring tools.
- Ignoring file hashes when evidence needs traceability.
- Writing warnings that are too vague for a reviewer to act on.

## 💡 Reminder

When a PDF is evidence, keep enough metadata to trace it, but avoid copying private document contents into casual logs.

## 🧼 Clean-Code Lens

- Keep PDF inspection separate from business decisions.
- Hash evidence files when integrity matters.
- Store page counts and review flags before extracting text.
- Make extraction warnings visible in reports.
- Keep full-text extraction behind an explicit review policy.

## 🧪 Practice Tasks

1. Add a `file_size_bytes` field to the evidence record.
2. Add a warning when a PDF has zero pages.
3. Add a `source_system` field supplied by the caller.
4. Write a review checklist for deciding whether text extraction is acceptable.

## ✅ Knowledge Check

1. Why is PDF text extraction more fragile than reading CSV rows?
2. What does a SHA-256 hash help prove about an evidence file?
3. Why does the example set `needs_human_review` to `True`?
4. What metadata field does the example read?
5. Why should full PDF text usually stay out of routine logs?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: layout, scans, missing text layer, reading order
END

CHECK 2
BEGIN
  CONSIDER: integrity, same bytes, evidence trace
END

CHECK 3
BEGIN
  CONSIDER: extraction uncertainty, human decision, fixed layout
END

CHECK 4
BEGIN
  CONSIDER: /Title, metadata dictionary
END

CHECK 5
BEGIN
  CONSIDER: private content, overexposure, audit scope
END
```

## 🔗 Resources

- [Official Python 3.14 hashlib documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pypdf official text extraction guide](https://pypdf.readthedocs.io/en/6.1.1/user/extract-text.html)

## 🧭 Takeaways

- PDFs are often evidence files, not clean databases.
- Page counts, metadata, and hashes are useful low-risk signals.
- Text extraction should be explicit, reviewed, and privacy-aware.

