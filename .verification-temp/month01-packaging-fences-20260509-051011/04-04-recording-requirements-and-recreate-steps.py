from __future__ import annotations


DISALLOWED_FRAGMENTS = ("http://", "https://", "file:", "${", "%", "\\Users\\", "/home/")


def clean_requirement_lines(text: str) -> list[str]:
    cleaned: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if any(fragment in line for fragment in DISALLOWED_FRAGMENTS):
            raise ValueError(f"requirement contains a private or risky fragment: {line}")
        if line.startswith(("-r ", "--requirement", "-c ", "--constraint")):
            raise ValueError("nested requirement files are beyond this beginner checklist")
        cleaned.append(line)
    return cleaned


def main() -> None:
    sample = """
    # Direct project dependencies
    requests>=2.32,<3
    rich>=13,<14
    """
    for requirement in clean_requirement_lines(sample):
        print(requirement)


if __name__ == "__main__":
    main()
