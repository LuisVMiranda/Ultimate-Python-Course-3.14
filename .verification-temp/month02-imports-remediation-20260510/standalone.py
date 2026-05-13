from pathlib import Path


def category_for(path: Path) -> str:
    categories = {
        ".csv": "data",
        ".jpg": "images",
        ".pdf": "documents",
        ".txt": "text",
    }
    return categories.get(path.suffix.lower(), "other")


def describe_file(path: Path) -> str:
    category = category_for(path)
    return f"{path.name}: {category}"


def main() -> None:
    sample = Path("report.csv")
    print(describe_file(sample))


if __name__ == "__main__":
    main()