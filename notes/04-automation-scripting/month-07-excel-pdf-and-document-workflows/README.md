# Month 07: Excel, PDF, And Document Workflows

## 🎯 Month Goal

By the end of this month, you will be able to build a safe office automation workflow that reads spreadsheet-style data, creates Excel workbooks, inspects PDF evidence, generates Word and HTML reports, and packages the outputs into a reviewable office report pack.

This month is about professional judgment as much as tools. Office files often contain private names, money-like values, contract details, customer notes, and manually edited data. A good automation developer protects originals, validates inputs, writes clear manifests, and makes every generated file easy to review.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Office workflow boundaries and file formats | Explain when to automate CSV, XLSX, PDF, DOCX, HTML, and ZIP outputs. |
| 2 | Excel workbook generation and spreadsheet validation | Create and read workbooks without overwriting important files. |
| 3 | PDF and document review workflows | Extract safe evidence, generate readable reports, and avoid trusting unverified document text. |
| 4 | Office report pack capstone | Build a packaged report with spreadsheet, document, PDF evidence, HTML summary, manifest, and tests. |

## Lessons

1. `01-office-automation-boundaries-and-file-formats.md`
2. `02-creating-excel-workbooks-with-openpyxl.md`
3. `03-reading-spreadsheets-and-validating-rows.md`
4. `04-pdf-intake-metadata-and-review-evidence.md`
5. `05-generating-word-html-and-review-documents.md`
6. `06-office-report-pack-capstone.md`

## Capstone

Build an office report pack generator for a small operations team. The tool will:

- accept clean in-memory records for a weekly office summary;
- create an Excel workbook for analysts;
- create a Word document for managers;
- create a PDF evidence summary for archive review;
- create an HTML summary that can be printed to PDF by office software;
- create a JSON manifest with file hashes and row counts;
- package all generated outputs into a ZIP archive with relative archive paths only;
- include tests that verify generated artifacts before handoff.

## Quality Gates

- Learner can explain why office automation should never overwrite originals by default.
- Learner can create and validate workbook data with clear headers and row-level errors.
- Learner can inspect PDF metadata and page counts without pretending PDF text extraction is always reliable.
- Learner can generate reviewable Word, HTML, JSON, and ZIP outputs.
- Learner can write tests for generated files, manifests, and archive contents.
- Learner can identify privacy risks in document contents, file names, logs, and report packs.

