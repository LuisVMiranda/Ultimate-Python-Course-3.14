from pathlib import Path


CATEGORY_BY_EXTENSION = {
    ".pdf": "documents",
    ".docx": "documents",
    ".jpg": "images",
    ".jpeg": "images",
    ".png": "images",
    ".csv": "data",
    ".txt": "text",
}


def category_for(path: Path) -> str:
    return CATEGORY_BY_EXTENSION.get(path.suffix.lower(), "other")