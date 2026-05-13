from pathlib import Path


def build_plan(source: Path, apply_changes: bool) -> list[str]:
    mode = "APPLY" if apply_changes else "PREVIEW"
    return [f"{mode}: scan {source}"]


def run(argv: list[str]) -> int:
    if not argv:
        print("Usage: organize SOURCE [--apply]")
        return 2

    source = Path(argv[0])
    apply_changes = "--apply" in argv[1:]

    for line in build_plan(source, apply_changes):
        print(line)

    return 0


def main() -> int:
    import sys

    return run(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())