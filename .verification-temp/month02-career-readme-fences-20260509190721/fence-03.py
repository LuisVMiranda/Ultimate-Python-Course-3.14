REQUIRED_HEADINGS = (
    "## Prerequisites",
    "## Setup",
    "## Usage",
    "## Example Output",
)


def missing_headings(markdown: str) -> list[str]:
    return [heading for heading in REQUIRED_HEADINGS if heading not in markdown]


def review_setup_sections(markdown: str) -> str:
    missing = missing_headings(markdown)
    if missing:
        return "Missing sections: " + ", ".join(missing)
    return "Setup and usage sections are present."


draft = """# Study Ledger

## Prerequisites

- Python 3.14

## Setup

Create a local `generated/` folder for practice output.

## Usage

Run the script from the project root.

## Example Output

The script writes `PUBLIC_LEARNING_LOG.md`.
"""

print(review_setup_sections(draft))
