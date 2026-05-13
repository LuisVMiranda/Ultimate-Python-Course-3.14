from pathlib import Path

from organizer.planner import category_for


def main() -> None:
    sample = Path("invoice.pdf")
    category = category_for(sample)
    print(f"{sample.name} belongs in {category}")


if __name__ == "__main__":
    main()