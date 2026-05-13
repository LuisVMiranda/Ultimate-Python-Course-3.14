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