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